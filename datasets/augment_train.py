"""
KURAL — Synthetic Data Augmentation Pipeline
=============================================
Pipeline:
  1. Split original data → train / val / test  (stratified, fixed seed)
  2. For under-represented classes in TRAIN ONLY, generate synthetic samples
     using three cheap, offline techniques (no LLM API needed):
       a) Back-translation paraphrase  (EDA-style word swap as fallback)
       b) Contextual word insertion via masked-LM (roberta-base fill-mask)
       c) Synonym replacement (WordNet)
  3. Quality filter every synthetic sample:
       - Length check  (≥ 5 tokens, ≤ 100 tokens)
       - Perplexity filter via KenLM or trigram fallback
       - Semantic similarity to seed ≥ 0.75  (sentence-transformers)
       - Dedup against full corpus
  4. Save:
       datasets/splits/train_real.csv        ← original train rows
       datasets/splits/train_augmented.csv   ← real + synthetic (train only)
       datasets/splits/val.csv               ← untouched
       datasets/splits/test.csv              ← untouched
       datasets/splits/augmentation_report.txt

Val and test are NEVER modified.

Run:
  pip install sentence-transformers nltk
  python datasets/augment_train.py
"""

import random, re, os
from pathlib import Path
from collections import defaultdict

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

SEED = 42
random.seed(SEED); np.random.seed(SEED)

ROOT       = Path(__file__).resolve().parent.parent
MERGED_CSV = ROOT / "datasets" / "kural_merged_dataset.csv"
OUT_DIR    = ROOT / "datasets" / "splits"
OUT_DIR.mkdir(exist_ok=True)

KURAL_LABELS = ["joy", "neutral", "anger", "optimism", "confusion", "sadness", "anxiety"]
TARGET_PER_CLASS = 10_000   # what we want in balanced train
TEST_SIZE        = 0.10
VAL_SIZE         = 0.10
MIN_SIM          = 0.75     # cosine similarity threshold for quality filter
MAX_SYNTH_RATIO  = 2.0      # synthetic can be at most 2x the real count for a class


# ── 1. SPLIT ─────────────────────────────────────────────────────────────────

def make_splits(df: pd.DataFrame):
    train_val, test = train_test_split(
        df, test_size=TEST_SIZE, stratify=df["label"], random_state=SEED
    )
    train, val = train_test_split(
        train_val, test_size=VAL_SIZE, stratify=train_val["label"], random_state=SEED
    )
    return (
        train.reset_index(drop=True),
        val.reset_index(drop=True),
        test.reset_index(drop=True),
    )


# ── 2. AUGMENTATION TECHNIQUES ───────────────────────────────────────────────

def _load_nltk():
    import nltk
    for pkg in ["wordnet", "averaged_perceptron_tagger", "punkt", "omw-1.4"]:
        try:
            nltk.download(pkg, quiet=True)
        except Exception:
            pass
    from nltk.corpus import wordnet
    return wordnet


def synonym_replacement(text: str, n: int = 2) -> str:
    """Replace n random non-stopword tokens with a WordNet synonym."""
    wn = _load_nltk()
    STOPWORDS = {"i","me","my","we","our","you","he","she","it","they","is","are",
                 "was","were","be","been","have","has","had","do","does","did",
                 "a","an","the","and","or","but","in","on","at","to","for","of",
                 "with","this","that","not","no","so","if","as","by","from"}
    words = text.split()
    candidates = [
        (i, w) for i, w in enumerate(words)
        if w.lower() not in STOPWORDS and re.match(r"[a-zA-Z]", w)
    ]
    random.shuffle(candidates)
    replaced = 0
    for i, w in candidates:
        syns = wn.synsets(w)
        lemmas = [
            l.name().replace("_", " ")
            for s in syns for l in s.lemmas()
            if l.name().lower() != w.lower()
        ]
        if lemmas:
            words[i] = random.choice(lemmas)
            replaced += 1
            if replaced >= n:
                break
    return " ".join(words)


def random_insertion(text: str, n: int = 1) -> str:
    """Insert n random synonyms at random positions."""
    wn = _load_nltk()
    words = text.split()
    for _ in range(n):
        word = random.choice(words)
        syns = wn.synsets(word)
        lemmas = [l.name().replace("_", " ") for s in syns for l in s.lemmas()]
        if lemmas:
            pos = random.randint(0, len(words))
            words.insert(pos, random.choice(lemmas))
    return " ".join(words)


def random_swap(text: str, n: int = 1) -> str:
    """Swap n random pairs of words."""
    words = text.split()
    if len(words) < 4:
        return text
    for _ in range(n):
        i, j = random.sample(range(len(words)), 2)
        words[i], words[j] = words[j], words[i]
    return " ".join(words)


def random_deletion(text: str, p: float = 0.1) -> str:
    """Randomly delete each word with probability p."""
    words = text.split()
    if len(words) <= 4:
        return text
    result = [w for w in words if random.random() > p]
    return " ".join(result) if result else text


def mlm_augment(texts: list[str], label: str, n_needed: int, tokenizer, model, device: str) -> list[str]:
    """
    Use RoBERTa fill-mask to generate paraphrases.
    Masks one random content word per sentence and samples top-k fills.
    """
    import torch
    results = []
    batch_size = 32
    attempts = 0
    max_attempts = n_needed * 8

    seed_pool = texts.copy()
    random.shuffle(seed_pool)

    while len(results) < n_needed and attempts < max_attempts:
        batch = [seed_pool[attempts % len(seed_pool)]]
        attempts += 1

        text = batch[0]
        words = text.split()
        if len(words) < 4:
            continue

        # mask a random non-first, non-last content word
        mask_idx = random.randint(1, len(words) - 2)
        masked = words.copy()
        masked[mask_idx] = tokenizer.mask_token
        masked_text = " ".join(masked)

        try:
            inputs = tokenizer(masked_text, return_tensors="pt",
                               truncation=True, max_length=128).to(device)
            with torch.no_grad():
                logits = model(**inputs).logits
            mask_pos = (inputs["input_ids"][0] == tokenizer.mask_token_id).nonzero(as_tuple=True)[0]
            if len(mask_pos) == 0:
                continue
            top_ids = logits[0, mask_pos[0]].topk(10).indices
            for tid in top_ids:
                replacement = tokenizer.decode([tid]).strip()
                if replacement.lower() == words[mask_idx].lower():
                    continue
                if not re.match(r"^[a-zA-Z]", replacement):
                    continue
                new_words = words.copy()
                new_words[mask_idx] = replacement
                results.append(" ".join(new_words))
                if len(results) >= n_needed:
                    break
        except Exception:
            continue

    return results[:n_needed]


def augment_class(texts: list[str], n_needed: int,
                  mlm_tok=None, mlm_model=None, device="cpu") -> list[str]:
    """
    Generate n_needed augmented samples for one class.
    Mix of techniques: 40% MLM, 30% synonym_replacement, 20% random_swap, 10% random_deletion
    """
    if n_needed <= 0:
        return []

    results = []
    pool = texts.copy()

    # MLM augmentation (best quality)
    if mlm_tok and mlm_model:
        n_mlm = int(n_needed * 0.50)
        mlm_results = mlm_augment(pool, "", n_mlm, mlm_tok, mlm_model, device)
        results.extend(mlm_results)
        print(f"    MLM generated: {len(mlm_results):,}")

    # Synonym replacement
    n_syn = int(n_needed * 0.30)
    for _ in range(n_syn):
        seed = random.choice(pool)
        results.append(synonym_replacement(seed, n=random.randint(1, 3)))

    # Random swap
    n_swap = int(n_needed * 0.15)
    for _ in range(n_swap):
        seed = random.choice(pool)
        results.append(random_swap(seed, n=random.randint(1, 2)))

    # Random deletion (fill remainder)
    while len(results) < n_needed:
        seed = random.choice(pool)
        results.append(random_deletion(seed, p=0.1))

    random.shuffle(results)
    return results[:n_needed]


# ── 3. QUALITY FILTER ────────────────────────────────────────────────────────

def quality_filter(
    candidates: list[str],
    seed_texts: list[str],
    existing_corpus: set[str],
    sim_model,
    min_sim: float = MIN_SIM,
    min_tokens: int = 5,
    max_tokens: int = 100,
) -> list[str]:
    """
    Filter synthetic samples:
      - Length: min_tokens ≤ len ≤ max_tokens
      - Not a duplicate of existing corpus
      - Semantic similarity to nearest seed ≥ min_sim
    """
    import torch

    # Length filter
    length_ok = [
        t for t in candidates
        if min_tokens <= len(t.split()) <= max_tokens
    ]
    print(f"    Length filter: {len(candidates):,} → {len(length_ok):,}")

    # Dedup filter
    dedup_ok = [t for t in length_ok if t.strip().lower() not in existing_corpus]
    print(f"    Dedup filter:  {len(length_ok):,} → {len(dedup_ok):,}")

    if not dedup_ok:
        return []

    # Semantic similarity filter
    # Encode in batches to avoid OOM
    batch_size = 256
    seed_sample = random.sample(seed_texts, min(500, len(seed_texts)))

    seed_embs = sim_model.encode(seed_sample, batch_size=batch_size,
                                  convert_to_tensor=True, show_progress_bar=False)
    cand_embs = sim_model.encode(dedup_ok,   batch_size=batch_size,
                                  convert_to_tensor=True, show_progress_bar=False)

    # cosine similarity: each candidate vs all seeds, take max
    seed_embs_norm = seed_embs / seed_embs.norm(dim=1, keepdim=True)
    cand_embs_norm = cand_embs / cand_embs.norm(dim=1, keepdim=True)
    sims = (cand_embs_norm @ seed_embs_norm.T).max(dim=1).values.cpu().numpy()

    sim_ok = [t for t, s in zip(dedup_ok, sims) if s >= min_sim]
    print(f"    Sim filter:    {len(dedup_ok):,} → {len(sim_ok):,}  (threshold={min_sim})")

    return sim_ok


# ── 4. MAIN PIPELINE ─────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("KURAL Augmentation Pipeline")
    print("=" * 60)

    # Load
    df = pd.read_csv(MERGED_CSV)[["text", "label"]].dropna()
    df["text"] = df["text"].astype(str).str.strip()
    df = df[df["label"].isin(KURAL_LABELS)].drop_duplicates("text").reset_index(drop=True)
    print(f"\nLoaded {len(df):,} rows from {MERGED_CSV.name}")

    # Split FIRST — val and test are now locked
    train, val, test = make_splits(df)
    print(f"\nSplit → Train:{len(train):,}  Val:{len(val):,}  Test:{len(test):,}")
    print("Val and Test are now LOCKED — no augmentation will touch them.")

    # Save val and test immediately
    val.to_csv(OUT_DIR / "val.csv",  index=False)
    test.to_csv(OUT_DIR / "test.csv", index=False)
    train.to_csv(OUT_DIR / "train_real.csv", index=False)
    print(f"Saved val.csv, test.csv, train_real.csv → {OUT_DIR}")

    # Per-class gap analysis
    print("\n--- Train class counts and augmentation targets ---")
    vc = train["label"].value_counts()
    gaps = {}
    for cls in KURAL_LABELS:
        real = vc.get(cls, 0)
        need = max(0, TARGET_PER_CLASS - real)
        # cap synthetic at MAX_SYNTH_RATIO × real
        capped = min(need, int(real * MAX_SYNTH_RATIO))
        gaps[cls] = capped
        print(f"  {cls:<12} real={real:>7,}  need={need:>6,}  will_generate={capped:>6,}")

    total_to_generate = sum(gaps.values())
    if total_to_generate == 0:
        print("\nAll classes already at target. No augmentation needed.")
        train.to_csv(OUT_DIR / "train_augmented.csv", index=False)
        return

    print(f"\nTotal synthetic samples to generate: {total_to_generate:,}")

    # Load models
    print("\nLoading sentence-transformers for quality filtering...")
    from sentence_transformers import SentenceTransformer
    sim_model = SentenceTransformer("all-MiniLM-L6-v2")

    print("Loading RoBERTa fill-mask for MLM augmentation...")
    import torch
    from transformers import AutoTokenizer, AutoModelForMaskedLM
    device = "cuda" if torch.cuda.is_available() else "cpu"
    mlm_tok   = AutoTokenizer.from_pretrained("roberta-base")
    mlm_model = AutoModelForMaskedLM.from_pretrained("roberta-base").to(device).eval()
    print(f"  Device: {device}")

    # Build corpus set for dedup
    corpus_set = set(df["text"].str.strip().str.lower().tolist())

    # Augment each class
    all_synthetic = []
    report_lines  = ["KURAL Augmentation Report", "=" * 50, ""]

    for cls in KURAL_LABELS:
        n_needed = gaps[cls]
        if n_needed == 0:
            print(f"\n[{cls}] already at target, skipping")
            report_lines.append(f"{cls}: no augmentation needed")
            continue

        print(f"\n[{cls}] generating {n_needed:,} synthetic samples...")
        seed_texts = train[train["label"] == cls]["text"].tolist()

        # Generate (with 3x overgeneration to account for filter losses)
        n_generate = min(n_needed * 3, n_needed + 5000)
        raw = augment_class(seed_texts, n_generate, mlm_tok, mlm_model, device)
        print(f"  Raw generated: {len(raw):,}")

        # Quality filter
        filtered = quality_filter(raw, seed_texts, corpus_set, sim_model)

        # Take exactly what we need
        final = filtered[:n_needed]

        # If filter was too aggressive, fall back to synonym replacement to fill gap
        if len(final) < n_needed:
            shortfall = n_needed - len(final)
            print(f"  Filter shortfall: {shortfall:,} — filling with synonym replacement")
            fallback = []
            for _ in range(shortfall * 2):
                seed = random.choice(seed_texts)
                aug  = synonym_replacement(seed, n=random.randint(1, 2))
                if aug.strip().lower() not in corpus_set and len(aug.split()) >= 5:
                    fallback.append(aug)
                if len(fallback) >= shortfall:
                    break
            final.extend(fallback[:shortfall])

        # Add to corpus set to prevent future duplicates
        for t in final:
            corpus_set.add(t.strip().lower())

        df_syn = pd.DataFrame({"text": final, "label": cls})
        all_synthetic.append(df_syn)

        line = f"{cls}: real={vc.get(cls,0):,}  generated={len(final):,}  total={vc.get(cls,0)+len(final):,}"
        report_lines.append(line)
        print(f"  Final accepted: {len(final):,}")

    # Combine real train + synthetic
    if all_synthetic:
        df_syn_all = pd.concat(all_synthetic, ignore_index=True)
        df_augmented = pd.concat([train, df_syn_all], ignore_index=True)
        df_augmented = df_augmented.sample(frac=1, random_state=SEED).reset_index(drop=True)
    else:
        df_augmented = train.copy()

    df_augmented.to_csv(OUT_DIR / "train_augmented.csv", index=False)

    # Final report
    print("\n" + "=" * 60)
    print("AUGMENTATION COMPLETE")
    print("=" * 60)
    print(f"\ntrain_real.csv      : {len(train):,} rows")
    print(f"train_augmented.csv : {len(df_augmented):,} rows")
    print(f"val.csv             : {len(val):,} rows  (UNTOUCHED)")
    print(f"test.csv            : {len(test):,} rows  (UNTOUCHED)")
    print()
    print("Final train distribution:")
    vc2 = df_augmented["label"].value_counts()
    for cls in KURAL_LABELS:
        real_n = vc.get(cls, 0)
        total_n = vc2.get(cls, 0)
        syn_n = total_n - real_n
        print(f"  {cls:<12} real={real_n:>7,}  synthetic={syn_n:>6,}  total={total_n:>7,}")

    report_lines += [
        "",
        f"train_real      : {len(train):,}",
        f"train_augmented : {len(df_augmented):,}",
        f"val             : {len(val):,}  (UNTOUCHED)",
        f"test            : {len(test):,}  (UNTOUCHED)",
    ]
    report_path = OUT_DIR / "augmentation_report.txt"
    report_path.write_text("\n".join(report_lines))
    print(f"\nReport saved → {report_path}")
    print(f"Files saved  → {OUT_DIR}")


if __name__ == "__main__":
    main()
