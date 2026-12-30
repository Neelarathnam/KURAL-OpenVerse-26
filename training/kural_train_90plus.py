"""
KURAL 90%+ Training Script
Run this entirely in Google Colab after uploading kural_merged_dataset.csv
"""
import os, random, json
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.utils import resample
from torch.utils.data import Dataset, DataLoader
from transformers import (
    AutoTokenizer, AutoModelForSequenceClassification,
    get_linear_schedule_with_warmup
)

# ── CONFIG ────────────────────────────────────────────────────────────────────
SEED          = 42
BASE_MODEL    = "roberta-base"       # fits in Colab free T4 (12GB)
MAX_LEN       = 128
BATCH_SIZE    = 32                   # effective 32 with no grad accum needed
EPOCHS        = 8
LR            = 2e-5
WARMUP_RATIO  = 0.10                 # increased: better convergence for emotion tasks
WEIGHT_DECAY  = 0.01
TARGET        = 6_000                # per class — safe max given anxiety has ~3k real samples
                                     # 10k forced 3.3x duplication of anxiety → overfitting
USE_CLASS_WEIGHTS = False            # train is already balanced; avoid double correction
TEST_SIZE     = 0.10
VAL_SIZE      = 0.10
DEVICE        = "cuda" if torch.cuda.is_available() else "cpu"
MODEL_OUT     = Path("/content/kural-roberta")
SPLITS_OUT    = Path("/content/splits")

KURAL_LABELS  = ["joy","neutral","anger","optimism","confusion","sadness","anxiety"]
LABEL2ID      = {l:i for i,l in enumerate(KURAL_LABELS)}
ID2LABEL      = {i:l for i,l in enumerate(KURAL_LABELS)}

MODEL_OUT.mkdir(exist_ok=True)
SPLITS_OUT.mkdir(exist_ok=True)

def set_seed(s=SEED):
    random.seed(s); np.random.seed(s); torch.manual_seed(s)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(s)
set_seed()

# ── STEP 1: COLLECT ALL REAL DATA ────────────────────────────────────────────
def collect_external():
    from datasets import load_dataset

    def safe(name, cfg=None):
        try:
            ds = load_dataset(name, cfg) if cfg else load_dataset(name)
            print(f"  [ok] {name}")
            return ds
        except Exception as e:
            print(f"  [skip] {name}: {e}")
            return None

    rows = []

    # dair-ai/emotion: 0=sadness,1=joy,2=love->joy,3=anger,4=fear->anxiety,5=surprise->confusion
    DAIR = {0:"sadness",1:"joy",2:"joy",3:"anger",4:"anxiety",5:"confusion"}
    ds = safe("dair-ai/emotion","split")
    if ds:
        for sp in ds:
            for r in ds[sp]:
                lbl = DAIR.get(r["label"])
                if lbl: rows.append((r["text"].strip(), lbl))

    # tweet_eval: 0=anger,1=joy,2=optimism,3=sadness
    TWEET = {0:"anger",1:"joy",2:"optimism",3:"sadness"}
    ds = safe("cardiffnlp/tweet_eval","emotion")
    if ds:
        for sp in ds:
            for r in ds[sp]:
                lbl = TWEET.get(r["label"])
                if lbl: rows.append((r["text"].strip(), lbl))

    # empathetic_dialogues — use parquet mirror (facebook/empathetic_dialogues
    # uses a loading script that is no longer supported by HuggingFace datasets>=3)
    EMP = {
        "afraid":"anxiety","anxious":"anxiety","terrified":"anxiety",
        "nervous":"anxiety","apprehensive":"anxiety","embarrassed":"anxiety",
        "sad":"sadness","grieving":"sadness","lonely":"sadness",
        "devastated":"sadness","disappointed":"sadness","guilty":"sadness","ashamed":"sadness",
        "confused":"confusion","surprised":"confusion","curious":"confusion",
        "hopeful":"optimism","anticipating":"optimism","excited":"optimism",
        "proud":"optimism","prepared":"optimism","trusting":"optimism",
        "joyful":"joy","grateful":"joy","content":"joy","caring":"joy",
        "angry":"anger","furious":"anger","disgusted":"anger",
    }
    ds = safe("bdotloh/empathetic-dialogues")  # parquet mirror, no loading script
    if ds:
        for sp in ds:
            for r in ds[sp]:
                lbl = EMP.get(r.get("context","") or r.get("emotion",""))
                if lbl:
                    utt = r.get("utterance") or r.get("text","")
                    rows.append((str(utt).replace("_comma_",",").strip(), lbl))

    # isear
    ISEAR = {"joy":"joy","fear":"anxiety","anger":"anger","sadness":"sadness",
             "disgust":"anger","shame":"anxiety","guilt":"sadness"}
    ds = safe("google-research-datasets/isear")
    if ds:
        for sp in ds:
            for r in ds[sp]:
                lbl = ISEAR.get(str(r.get("label","")).lower())
                if lbl: rows.append((str(r["text"]).strip(), lbl))

    # wassa2017
    WASSA = {"anger":"anger","fear":"anxiety","joy":"joy","sadness":"sadness"}
    ds = safe("caisa-aut/wassa2017")
    if ds:
        for sp in ds:
            for r in ds[sp]:
                lbl = WASSA.get(str(r.get("emotion","")).lower())
                if lbl: rows.append((str(r["text"]).strip(), lbl))

    # xed_en_fi
    XED = {0:"anger",1:"optimism",2:"anger",3:"anxiety",4:"joy",
           5:"sadness",6:"confusion",7:"optimism"}
    ds = safe("Helsinki-NLP/xed_en_fi","en-en")
    if ds:
        for sp in ds:
            for r in ds[sp]:
                for lid in r.get("labels",[]):
                    lbl = XED.get(lid)
                    if lbl: rows.append((str(r["sentence"]).strip(), lbl))

    # daily_dialog
    DD = {0:"neutral",1:"anger",2:"anger",3:"anxiety",4:"joy",5:"sadness",6:"confusion"}
    ds = safe("roskoN/daily_dialog")
    if ds:
        for sp in ds:
            for r in ds[sp]:
                for utt,emo in zip(r["dialog"],r["emotion"]):
                    lbl = DD.get(emo)
                    if lbl: rows.append((str(utt).strip(), lbl))

    # sem_eval_2018
    ds = safe("cardiffnlp/sem_eval_2018_task_1","subtask5.english")
    if ds:
        for sp in ds:
            for r in ds[sp]:
                t = str(r["Tweet"]).strip()
                if r.get("joy"):      rows.append((t,"joy"))
                if r.get("anger"):    rows.append((t,"anger"))
                if r.get("sadness"):  rows.append((t,"sadness"))
                if r.get("optimism"): rows.append((t,"optimism"))
                if r.get("fear"):     rows.append((t,"anxiety"))

    return rows


# ── STEP 2: BUILD CLEAN DATASET ───────────────────────────────────────────────
def build_dataset(base_csv: str, ext_rows: list) -> pd.DataFrame:
    df_base = pd.read_csv(base_csv)[["text","label"]].dropna()
    df_base = df_base[df_base["label"].isin(KURAL_LABELS)]

    df_ext = pd.DataFrame(ext_rows, columns=["text","label"])
    df_ext = df_ext[df_ext["label"].isin(KURAL_LABELS)]

    df = pd.concat([df_base, df_ext], ignore_index=True)
    df["text"] = df["text"].astype(str).str.strip()

    # Quality filters
    df = df[df["text"].str.split().str.len() >= 3]
    df = df[df["text"].str.split().str.len() <= 100]
    df = df[df["text"].str.len() >= 10]
    df = df.drop_duplicates("text").reset_index(drop=True)

    print(f"\nFull dataset after quality filter: {len(df):,}")
    vc = df["label"].value_counts()
    for k in KURAL_LABELS:
        v = vc.get(k,0)
        print(f"  {k:<12} {v:>8,}")
    return df


# ── STEP 3: SPLIT — lock val/test first ───────────────────────────────────────
def make_splits(df: pd.DataFrame):
    tr_val, test = train_test_split(
        df, test_size=TEST_SIZE, stratify=df["label"], random_state=SEED)
    train, val = train_test_split(
        tr_val, test_size=VAL_SIZE, stratify=tr_val["label"], random_state=SEED)

    train = train.reset_index(drop=True)
    val   = val.reset_index(drop=True)
    test  = test.reset_index(drop=True)

    # Save immediately — these never change
    val.to_csv(SPLITS_OUT/"val.csv",   index=False)
    test.to_csv(SPLITS_OUT/"test.csv", index=False)
    train.to_csv(SPLITS_OUT/"train_raw.csv", index=False)

    print(f"\nSplit: Train={len(train):,}  Val={len(val):,}  Test={len(test):,}")
    print("Val and Test LOCKED.")
    return train, val, test


# ── STEP 4: BALANCE TRAIN ONLY ────────────────────────────────────────────────
def balance_train(train: pd.DataFrame) -> pd.DataFrame:
    parts = []
    print(f"\nBalancing train to {TARGET:,} per class:")
    vc = train["label"].value_counts()
    for cls in KURAL_LABELS:
        sub = train[train["label"] == cls]
        n   = len(sub)
        if n == 0:
            print(f"  {cls:<12} MISSING — skipping")
            continue
        if n < TARGET:
            sub = resample(sub, replace=True, n_samples=TARGET, random_state=SEED)
            print(f"  {cls:<12} {n:>7,} → {TARGET:,}  (upsample {TARGET/n:.1f}x)")
        else:
            sub = sub.sample(TARGET, random_state=SEED)
            print(f"  {cls:<12} {n:>7,} → {TARGET:,}  (downsample)")
        parts.append(sub)
    df_bal = pd.concat(parts).sample(frac=1, random_state=SEED).reset_index(drop=True)
    print(f"  Total balanced train: {len(df_bal):,}")
    return df_bal


# ── STEP 5: DATASET CLASS ─────────────────────────────────────────────────────
class KuralDS(Dataset):
    def __init__(self, texts, labels, tok):
        enc = tok(list(texts), truncation=True, max_length=MAX_LEN,
                  padding="max_length", return_tensors="pt")
        self.ids  = enc["input_ids"]
        self.mask = enc["attention_mask"]
        self.lbls = torch.tensor(list(labels), dtype=torch.long)

    def __len__(self): return len(self.lbls)

    def __getitem__(self, i):
        return {"input_ids": self.ids[i],
                "attention_mask": self.mask[i],
                "labels": self.lbls[i]}


# ── STEP 6: METRICS ───────────────────────────────────────────────────────────
def metrics(preds, targets):
    preds   = np.array(preds)
    targets = np.array(targets)
    acc     = float((preds == targets).mean())
    f1s, ws = [], []
    for c in range(len(KURAL_LABELS)):
        tp = int(((preds==c)&(targets==c)).sum())
        fp = int(((preds==c)&(targets!=c)).sum())
        fn = int(((preds!=c)&(targets==c)).sum())
        p  = tp/(tp+fp) if tp+fp else 0.0
        r  = tp/(tp+fn) if tp+fn else 0.0
        f1 = 2*p*r/(p+r) if p+r else 0.0
        f1s.append(f1)
        ws.append(int((targets==c).sum()))
    macro_f1    = float(np.mean(f1s))
    weighted_f1 = float(np.average(f1s, weights=ws))
    return acc, macro_f1, weighted_f1, f1s


# ── STEP 7: TRAIN ─────────────────────────────────────────────────────────────
def train_model(train_df, val_df):
    print(f"\nDevice: {DEVICE}")
    tok = AutoTokenizer.from_pretrained(BASE_MODEL)

    print("Tokenizing...")
    tr_ds = KuralDS(train_df["text"], [LABEL2ID[l] for l in train_df["label"]], tok)
    va_ds = KuralDS(val_df["text"],   [LABEL2ID[l] for l in val_df["label"]],   tok)

    tr_dl = DataLoader(tr_ds, batch_size=BATCH_SIZE, shuffle=True,
                       num_workers=2, pin_memory=True)
    va_dl = DataLoader(va_ds, batch_size=BATCH_SIZE*2, shuffle=False,
                       num_workers=2, pin_memory=True)

    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL, num_labels=7, id2label=ID2LABEL, label2id=LABEL2ID
    ).to(DEVICE)

    # The training set is already balanced. Applying inverse-frequency weights
    # again would over-correct minority classes and can reduce calibration.
    cw = None
    if USE_CLASS_WEIGHTS:
        raw_csv = SPLITS_OUT / "train_raw.csv"
        vc_raw = pd.read_csv(raw_csv)["label"].value_counts() if raw_csv.exists() else train_df["label"].value_counts()
        counts = np.array([vc_raw.get(l, 1) for l in KURAL_LABELS], dtype=float)
        cw = torch.tensor(counts.sum() / (7 * counts), dtype=torch.float32).to(DEVICE)
        print(f"  Class weights: { {l:round(float(w),3) for l,w in zip(KURAL_LABELS,cw.cpu())} }")

    no_decay = ["bias","LayerNorm.weight"]
    params = [
        {"params":[p for n,p in model.named_parameters()
                   if not any(nd in n for nd in no_decay)], "weight_decay": WEIGHT_DECAY},
        {"params":[p for n,p in model.named_parameters()
                   if     any(nd in n for nd in no_decay)], "weight_decay": 0.0},
    ]
    opt   = torch.optim.AdamW(params, lr=LR)
    total = len(tr_dl) * EPOCHS
    sched = get_linear_schedule_with_warmup(opt, int(total*WARMUP_RATIO), total)
    scaler = torch.cuda.amp.GradScaler(enabled=(DEVICE=="cuda"))

    best_f1, best_ep, patience_cnt = 0.0, 0, 0
    history = []

    print(f"\n{'='*55}")
    print(f"Training {BASE_MODEL}  epochs={EPOCHS}  batch={BATCH_SIZE}  lr={LR}")
    print(f"{'='*55}")

    for ep in range(1, EPOCHS+1):
        # Train
        model.train()
        tr_loss = 0.0
        for batch in tr_dl:
            ids  = batch["input_ids"].to(DEVICE)
            mask = batch["attention_mask"].to(DEVICE)
            lbls = batch["labels"].to(DEVICE)
            with torch.cuda.amp.autocast(enabled=(DEVICE=="cuda")):
                out  = model(input_ids=ids, attention_mask=mask)
                # label_smoothing=0.1 reduces overconfidence on noisy GoEmotions labels
                loss = nn.functional.cross_entropy(out.logits, lbls, weight=cw, label_smoothing=0.1)
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt); scaler.update()
            sched.step(); opt.zero_grad()
            tr_loss += loss.item()

        # Eval
        model.eval()
        va_loss, all_p, all_t = 0.0, [], []
        with torch.no_grad():
            for batch in va_dl:
                ids  = batch["input_ids"].to(DEVICE)
                mask = batch["attention_mask"].to(DEVICE)
                lbls = batch["labels"].to(DEVICE)
                out  = model(input_ids=ids, attention_mask=mask)
                va_loss += nn.functional.cross_entropy(out.logits, lbls).item()
                all_p.extend(out.logits.argmax(-1).cpu().numpy())
                all_t.extend(lbls.cpu().numpy())

        acc, mf1, wf1, f1s = metrics(all_p, all_t)
        tr_loss /= len(tr_dl)
        va_loss /= len(va_dl)
        history.append({"epoch":ep,"train_loss":round(tr_loss,4),"val_loss":round(va_loss,4),
                         "acc":round(acc,4),"macro_f1":round(mf1,4),
                         "per_class_f1":{KURAL_LABELS[i]:round(f1s[i],4) for i in range(7)}})

        print(f"Ep {ep}/{EPOCHS}  tr={tr_loss:.4f}  va={va_loss:.4f}  "
              f"acc={acc:.3f}  mF1={mf1:.3f}")

        if mf1 > best_f1:
            best_f1 = mf1; best_ep = ep; patience_cnt = 0
            model.save_pretrained(str(MODEL_OUT))
            tok.save_pretrained(str(MODEL_OUT))
            print(f"  *** Best saved (epoch {ep}, macro_f1={mf1:.4f}) ***")
        else:
            patience_cnt += 1
            if patience_cnt >= 4:  # increased from 3 — gives more room to improve
                print(f"  Early stop at epoch {ep}")
                break

    json.dump(history, open(MODEL_OUT/"history.json","w"), indent=2)
    print(f"\nBest epoch: {best_ep}  Best macro F1: {best_f1:.4f}")
    return tok


# ── STEP 8: EVALUATE ON TEST ──────────────────────────────────────────────────
def evaluate_test(test_df, tok):
    model = AutoModelForSequenceClassification.from_pretrained(str(MODEL_OUT)).to(DEVICE)
    model.eval()

    te_ds = KuralDS(test_df["text"], [LABEL2ID[l] for l in test_df["label"]], tok)
    te_dl = DataLoader(te_ds, batch_size=BATCH_SIZE*2, shuffle=False,
                       num_workers=2, pin_memory=True)

    all_p, all_t = [], []
    with torch.no_grad():
        for batch in te_dl:
            ids  = batch["input_ids"].to(DEVICE)
            mask = batch["attention_mask"].to(DEVICE)
            out  = model(input_ids=ids, attention_mask=mask)
            all_p.extend(out.logits.argmax(-1).cpu().numpy())
            all_t.extend(batch["labels"].numpy())

    acc, mf1, wf1, f1s = metrics(all_p, all_t)

    print(f"\n{'='*55}")
    print(f"HELD-OUT TEST RESULTS  (n={len(test_df):,})")
    print(f"{'='*55}")
    print(f"  Accuracy    : {acc:.4f}  ({acc*100:.2f}%)")
    print(f"  Macro F1    : {mf1:.4f}")
    print(f"  Weighted F1 : {wf1:.4f}")
    print(f"\n  Per-class F1:")
    for i,cls in enumerate(KURAL_LABELS):
        flag = "OK " if f1s[i] >= 0.80 else "LOW"
        print(f"    {cls:<12} {f1s[i]:.4f}  {flag}")

    results = {
        "accuracy": acc, "macro_f1": mf1, "weighted_f1": wf1,
        "per_class_f1": {KURAL_LABELS[i]: f1s[i] for i in range(7)},
        "test_size": len(test_df),
        "model": BASE_MODEL,
    }
    json.dump(results, open(MODEL_OUT/"test_results.json","w"), indent=2)
    print(f"\nResults saved → {MODEL_OUT}/test_results.json")
    return results


# ── MAIN ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    set_seed()

    print("="*55)
    print("STEP 1: Collecting external data from HuggingFace...")
    print("="*55)
    ext_rows = collect_external()
    print(f"External rows: {len(ext_rows):,}")

    print("\n" + "="*55)
    print("STEP 2: Building clean dataset...")
    print("="*55)
    df = build_dataset("/content/datasets/kural_merged_dataset.csv", ext_rows)

    print("\n" + "="*55)
    print("STEP 3: Splitting (val/test locked)...")
    print("="*55)
    train_df, val_df, test_df = make_splits(df)

    print("\n" + "="*55)
    print("STEP 4: Balancing train split...")
    print("="*55)
    train_bal = balance_train(train_df)

    print("\n" + "="*55)
    print("STEP 5-7: Training...")
    print("="*55)
    tok = train_model(train_bal, val_df)

    print("\n" + "="*55)
    print("STEP 8: Final evaluation on held-out test...")
    print("="*55)
    results = evaluate_test(test_df, tok)

    print(f"\nDONE. Model saved → {MODEL_OUT}")
    print(f"To use in backend: copy {MODEL_OUT} to your project's model/kural-roberta/")
