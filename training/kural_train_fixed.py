# ================================================================
# KURAL RoBERTa — Fixed Training Script for Google Colab
# PROBLEM FIXED: Switched from regression (84% duplicate targets)
#                to 7-class classification + post-hoc 7D mapping.
# This gives the model a real learnable signal from text.
#
# HOW TO USE IN COLAB:
#   1. Upload this file to your Google Drive CapeStone/training/
#   2. Open a new Colab notebook
#   3. Run:
#      from google.colab import drive
#      drive.mount('/content/drive')
#      %cd /content/drive/MyDrive/CapeStone
#      !pip install -q transformers==4.40.0 datasets scikit-learn
#      !python training/kural_train_fixed.py
# ================================================================

import ast, json, os, random, sys
from pathlib import Path
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from transformers import get_cosine_schedule_with_warmup

# ── CONFIG ───────────────────────────────────────────────────
DRIVE_ROOT   = Path("/content/drive/MyDrive/CapeStone")
DATASET_PATH = DRIVE_ROOT / "datasets" / "kural_encoded_dataset.csv"
MODEL_OUT    = DRIVE_ROOT / "model" / "kural_roberta_cls"

BASE_MODEL   = "roberta-base"
MAX_LEN      = 128
BATCH_SIZE   = 16
GRAD_ACCUM   = 2        # effective batch = 32
EPOCHS       = 5
LR           = 2e-5
WEIGHT_DECAY = 0.01
WARMUP_RATIO = 0.06
DROPOUT      = 0.1
SEED         = 42
VAL_SPLIT    = 0.10
TEST_SPLIT   = 0.10
DEVICE       = "cuda" if torch.cuda.is_available() else "cpu"

# 7 KURAL classes (classification targets)
KURAL_LABELS = ["joy","neutral","anger","optimism","confusion","sadness","anxiety"]
LABEL2ID     = {l: i for i, l in enumerate(KURAL_LABELS)}
ID2LABEL     = {i: l for i, l in enumerate(KURAL_LABELS)}

# 7D dimension names (in exact order)
DIMS = [
    "Stress", "Anxiety", "Depressive Affect",
    "Positive Affect", "Cognitive Clarity",
    "Social Connectedness", "Motivation",
]

# GoEmotions → KURAL 7-class mapping
GE_LABELS = [
    "admiration","amusement","anger","annoyance","approval","caring",
    "confusion","curiosity","desire","disappointment","disapproval",
    "disgust","embarrassment","excitement","fear","gratitude","grief",
    "joy","love","nervousness","optimism","pride","realization","relief",
    "remorse","sadness","surprise","neutral",
]
GE_TO_KURAL = {
    "admiration":"joy","amusement":"joy","excitement":"joy",
    "gratitude":"joy","love":"joy","pride":"joy","joy":"joy",
    "relief":"joy","caring":"joy",
    "optimism":"optimism","approval":"optimism","desire":"optimism",
    "anger":"anger","annoyance":"anger","disgust":"anger","disapproval":"anger",
    "fear":"anxiety","nervousness":"anxiety","embarrassment":"anxiety",
    # curiosity and surprise -> confusion (not optimism)
    "confusion":"confusion","realization":"confusion",
    "curiosity":"confusion","surprise":"confusion",
    "sadness":"sadness","grief":"sadness","remorse":"sadness","disappointment":"sadness",
    "neutral":"neutral",
}

# 7D weights per KURAL class (for post-hoc mapping after classification)
CLASS_TO_7D = {
    "joy":      [0.05, 0.05, 0.00, 0.85, 0.58, 0.62, 0.72],
    "neutral":  [0.25, 0.25, 0.20, 0.45, 0.50, 0.40, 0.45],
    "anger":    [0.72, 0.45, 0.35, 0.12, 0.32, 0.22, 0.28],
    "optimism": [0.08, 0.12, 0.02, 0.68, 0.58, 0.48, 0.72],
    "confusion":[0.38, 0.42, 0.22, 0.22, 0.18, 0.30, 0.28],
    "sadness":  [0.42, 0.45, 0.72, 0.12, 0.26, 0.22, 0.18],
    "anxiety":  [0.58, 0.78, 0.35, 0.14, 0.28, 0.24, 0.28],
}

MODEL_OUT.mkdir(parents=True, exist_ok=True)
print(f"Device : {DEVICE}")
print(f"Output : {MODEL_OUT}")


# ── REPRODUCIBILITY ──────────────────────────────────────────
def set_seed(s=42):
    random.seed(s); np.random.seed(s); torch.manual_seed(s)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(s)
set_seed(SEED)


# ── DATASET LOADING ──────────────────────────────────────────
def load_data():
    print(f"\nLoading {DATASET_PATH}")
    df = pd.read_csv(DATASET_PATH)
    df = df.dropna(subset=["text","label_vector"]).drop_duplicates("text")
    print(f"  Rows after dedup: {len(df):,}")

    texts, class_labels = [], []
    for _, row in df.iterrows():
        vec = ast.literal_eval(row["label_vector"])
        active = [i for i, v in enumerate(vec) if v == 1]
        ge = GE_LABELS[active[0]] if active else "neutral"
        kural = GE_TO_KURAL.get(ge, "neutral")
        texts.append(str(row["text"]).strip())
        class_labels.append(LABEL2ID[kural])

    labels = np.array(class_labels, dtype=np.int64)
    from collections import Counter
    dist = Counter(labels)
    print("  Class distribution:")
    for i, name in enumerate(KURAL_LABELS):
        print(f"    {name:<12}: {dist[i]:>7,}")
    return texts, labels


def split_data(texts, labels):
    from sklearn.model_selection import train_test_split
    idx = np.arange(len(texts))
    tr_idx, te_idx = train_test_split(idx, test_size=TEST_SPLIT, stratify=labels, random_state=SEED)
    tr_idx, va_idx = train_test_split(tr_idx, test_size=VAL_SPLIT, stratify=labels[tr_idx], random_state=SEED)

    def pick(i):
        return [texts[j] for j in i], labels[i]

    tr_t, tr_l = pick(tr_idx)
    va_t, va_l = pick(va_idx)
    te_t, te_l = pick(te_idx)
    print(f"  Train:{len(tr_t):,}  Val:{len(va_t):,}  Test:{len(te_t):,}")

    pd.DataFrame({"text": te_t, "label": [KURAL_LABELS[l] for l in te_l]})\
      .to_csv(MODEL_OUT / "test_split.csv", index=False)
    return tr_t, tr_l, va_t, va_l, te_t, te_l


# ── DATASET CLASS ────────────────────────────────────────────
class KuralDataset(Dataset):
    def __init__(self, texts, labels, tokenizer):
        self.enc = tokenizer(
            texts, truncation=True, max_length=MAX_LEN,
            padding="max_length", return_tensors="pt"
        )
        self.labels = torch.tensor(labels, dtype=torch.long)

    def __len__(self): return len(self.labels)

    def __getitem__(self, i):
        return {
            "input_ids":      self.enc["input_ids"][i],
            "attention_mask": self.enc["attention_mask"][i],
            "labels":         self.labels[i],
        }


# ── METRICS ──────────────────────────────────────────────────
def compute_metrics(preds, targets):
    preds   = np.array(preds)
    targets = np.array(targets)
    acc     = float((preds == targets).mean())
    f1s, weights = [], []
    for c in range(len(KURAL_LABELS)):
        tp = int(((preds==c)&(targets==c)).sum())
        fp = int(((preds==c)&(targets!=c)).sum())
        fn = int(((preds!=c)&(targets==c)).sum())
        p  = tp/(tp+fp) if (tp+fp) else 0.0
        r  = tp/(tp+fn) if (tp+fn) else 0.0
        f1 = 2*p*r/(p+r) if (p+r) else 0.0
        f1s.append(f1); weights.append((targets==c).sum())
    macro_f1    = float(np.mean(f1s))
    weighted_f1 = float(np.average(f1s, weights=weights))
    return acc, macro_f1, weighted_f1, f1s


# ── TRAINING LOOP ────────────────────────────────────────────
def train_epoch(model, loader, optimizer, scheduler, scaler):
    model.train()
    total_loss = 0.0
    optimizer.zero_grad()
    for step, batch in enumerate(loader):
        ids  = batch["input_ids"].to(DEVICE)
        mask = batch["attention_mask"].to(DEVICE)
        lbl  = batch["labels"].to(DEVICE)
        with torch.cuda.amp.autocast(enabled=(DEVICE=="cuda")):
            out  = model(input_ids=ids, attention_mask=mask, labels=lbl)
            loss = out.loss / GRAD_ACCUM
        scaler.scale(loss).backward()
        if (step+1) % GRAD_ACCUM == 0:
            scaler.unscale_(optimizer)
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(optimizer); scaler.update()
            scheduler.step(); optimizer.zero_grad()
        total_loss += loss.item() * GRAD_ACCUM
    return total_loss / len(loader)


def eval_epoch(model, loader):
    model.eval()
    total_loss = 0.0
    all_preds, all_tgts = [], []
    with torch.no_grad():
        for batch in loader:
            ids  = batch["input_ids"].to(DEVICE)
            mask = batch["attention_mask"].to(DEVICE)
            lbl  = batch["labels"].to(DEVICE)
            out  = model(input_ids=ids, attention_mask=mask, labels=lbl)
            total_loss += out.loss.item()
            preds = out.logits.argmax(-1).cpu().numpy()
            all_preds.extend(preds); all_tgts.extend(lbl.cpu().numpy())
    acc, macro_f1, weighted_f1, f1s = compute_metrics(all_preds, all_tgts)
    return total_loss/len(loader), acc, macro_f1, weighted_f1, f1s


# ── MAIN TRAINING ────────────────────────────────────────────
def main():
    set_seed(SEED)
    texts, labels = load_data()
    tr_t, tr_l, va_t, va_l, te_t, te_l = split_data(texts, labels)

    print(f"\nLoading tokenizer: {BASE_MODEL}")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

    print("Tokenizing...")
    tr_ds = KuralDataset(tr_t, tr_l, tokenizer)
    va_ds = KuralDataset(va_t, va_l, tokenizer)
    te_ds = KuralDataset(te_t, te_l, tokenizer)
    tr_dl = DataLoader(tr_ds, batch_size=BATCH_SIZE, shuffle=True,  num_workers=2, pin_memory=True)
    va_dl = DataLoader(va_ds, batch_size=BATCH_SIZE, shuffle=False, num_workers=2, pin_memory=True)
    te_dl = DataLoader(te_ds, batch_size=BATCH_SIZE, shuffle=False, num_workers=2, pin_memory=True)

    print(f"\nBuilding model: {BASE_MODEL}")
    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL,
        num_labels=len(KURAL_LABELS),
        id2label=ID2LABEL, label2id=LABEL2ID,
        hidden_dropout_prob=DROPOUT,
        attention_probs_dropout_prob=DROPOUT,
    ).to(DEVICE)

    no_decay = ["bias","LayerNorm.weight"]
    params = [
        {"params":[p for n,p in model.named_parameters() if not any(nd in n for nd in no_decay)], "weight_decay":WEIGHT_DECAY},
        {"params":[p for n,p in model.named_parameters() if     any(nd in n for nd in no_decay)], "weight_decay":0.0},
    ]
    optimizer = torch.optim.AdamW(params, lr=LR)
    total_steps  = (len(tr_dl)//GRAD_ACCUM) * EPOCHS
    warmup_steps = int(total_steps * WARMUP_RATIO)
    scheduler = get_cosine_schedule_with_warmup(optimizer, warmup_steps, total_steps)
    scaler    = torch.cuda.amp.GradScaler(enabled=(DEVICE=="cuda"))

    print(f"\n{'='*55}")
    print(f"TRAINING  epochs={EPOCHS}  lr={LR}  batch={BATCH_SIZE*GRAD_ACCUM}")
    print(f"{'='*55}")

    best_val_loss = float("inf")
    best_epoch    = 0
    history       = []
    patience      = 3
    no_improve    = 0
    ckpt_path     = MODEL_OUT / "best_checkpoint.pt"

    for epoch in range(1, EPOCHS+1):
        tr_loss = train_epoch(model, tr_dl, optimizer, scheduler, scaler)
        va_loss, acc, macro_f1, wf1, f1s = eval_epoch(model, va_dl)
        history.append({"epoch":epoch,"train_loss":tr_loss,"val_loss":va_loss,
                         "acc":acc,"macro_f1":macro_f1})
        print(f"Epoch {epoch}/{EPOCHS} | Train={tr_loss:.4f} | Val={va_loss:.4f} | "
              f"Acc={acc:.3f} | MacroF1={macro_f1:.3f}")

        if va_loss < best_val_loss:
            best_val_loss = va_loss; best_epoch = epoch; no_improve = 0
            torch.save({"epoch":epoch,"model_state":model.state_dict(),
                        "val_loss":va_loss,"acc":acc,"macro_f1":macro_f1}, ckpt_path)
            print(f"  *** Best saved (epoch {epoch}) ***")
        else:
            no_improve += 1
            if no_improve >= patience:
                print(f"  Early stop at epoch {epoch}"); break

    json.dump(history, open(MODEL_OUT/"history.json","w"), indent=2)

    # Load best
    print(f"\nLoading best checkpoint (epoch {best_epoch})")
    ckpt = torch.load(ckpt_path, map_location=DEVICE)
    model.load_state_dict(ckpt["model_state"])

    # Test evaluation
    te_loss, acc, macro_f1, wf1, f1s = eval_epoch(model, te_dl)
    print(f"\n{'='*55}")
    print(f"HELD-OUT TEST RESULTS")
    print(f"{'='*55}")
    print(f"  Accuracy   : {acc:.3f}  ({acc*100:.1f}%)")
    print(f"  Macro F1   : {macro_f1:.3f}")
    print(f"  Weighted F1: {wf1:.3f}")
    print(f"\n  Per-class F1:")
    for i, name in enumerate(KURAL_LABELS):
        flag = "OK" if f1s[i] >= 0.80 else "LOW"
        print(f"    {name:<12}: {f1s[i]:.3f}  {flag}")

    results = {"best_epoch":best_epoch,"test_acc":acc,"macro_f1":macro_f1,
               "weighted_f1":wf1,"per_class_f1":{KURAL_LABELS[i]:f1s[i] for i in range(7)}}
    json.dump(results, open(MODEL_OUT/"eval_results.json","w"), indent=2)

    # Save model
    model.save_pretrained(str(MODEL_OUT))
    tokenizer.save_pretrained(str(MODEL_OUT))
    json.dump({"dims":DIMS,"class_to_7d":CLASS_TO_7D,"kural_labels":KURAL_LABELS},
              open(MODEL_OUT/"kural_config.json","w"), indent=2)
    print(f"\nModel saved -> {MODEL_OUT}")

    return model, tokenizer


# ── INFERENCE ────────────────────────────────────────────────
def predict_7d(model, tokenizer, text):
    """Returns (class_name, confidence, 7D_vector, all_probs_dict)"""
    model.eval()
    enc = tokenizer(text, truncation=True, max_length=MAX_LEN,
                    padding="max_length", return_tensors="pt")
    with torch.no_grad():
        logits = model(enc["input_ids"].to(DEVICE),
                       enc["attention_mask"].to(DEVICE)).logits[0].cpu()
    probs = torch.softmax(logits, dim=-1).numpy()
    pred_id   = int(probs.argmax())
    pred_class = KURAL_LABELS[pred_id]
    confidence = float(probs[pred_id])

    # Weighted 7D from all class probabilities
    vec = np.zeros(7, dtype=np.float32)
    for i, cls in enumerate(KURAL_LABELS):
        vec += probs[i] * np.array(CLASS_TO_7D[cls], dtype=np.float32)
    vec = np.clip(vec, 0.0, 1.0)

    all_probs = {KURAL_LABELS[i]: round(float(probs[i]),4) for i in range(7)}
    return pred_class, confidence, vec, all_probs


def format_output(text, pred_class, confidence, vec):
    levels = [(0.0,0.25,"VERY LOW"),(0.25,0.45,"LOW"),(0.45,0.60,"MODERATE"),
              (0.60,0.75,"HIGH"),(0.75,1.01,"VERY HIGH")]
    def lv(v):
        for lo,hi,l in levels:
            if lo<=v<hi: return l
        return "HIGH"
    print(f"\n{'='*52}")
    print(f"INPUT: {text}")
    print(f"EMOTION: {pred_class.upper()}  (confidence: {confidence:.0%})")
    print(f"\n7D EMOTIONAL STATE")
    print(f"{'='*52}")
    for i,d in enumerate(DIMS):
        pct = int(vec[i]*100)
        bar = "█"*(pct//5) + "░"*(20-pct//5)
        print(f"  {d:<22} {pct:3d}%  {bar}  {lv(vec[i])}")
    print(f"\n  Dominant: {DIMS[int(np.argmax(vec))]}")


# ── SANITY TEST ──────────────────────────────────────────────
def sanity_test(model, tokenizer):
    print(f"\n{'='*52}")
    print("4-SENTENCE SANITY TEST")
    print(f"{'='*52}")
    tests = [
        ("I am so stressed about my exams, I cannot sleep at night.",
         {"Stress":"HIGH","Anxiety":"HIGH","Positive Affect":"LOW"}),
        ("Today was amazing, I aced my presentation and feel wonderful.",
         {"Stress":"LOW","Anxiety":"LOW","Positive Affect":"HIGH"}),
        ("I feel completely empty and hopeless, nothing matters anymore.",
         {"Depressive Affect":"HIGH","Positive Affect":"LOW"}),
        ("I have no idea what is going on in any of my classes, I am confused.",
         {"Cognitive Clarity":"LOW"}),
    ]
    all_vecs = []
    for i,(txt,exp) in enumerate(tests):
        cls, conf, vec, probs = predict_7d(model, tokenizer, txt)
        all_vecs.append(vec)
        print(f"\nTEST {i+1}: {txt}")
        print(f"  Class : {cls}  ({conf:.0%})")
        print(f"  7D    : {' '.join(f'{v:.3f}' for v in vec)}")
        print(f"  Expect: {exp}")

    variance = np.array(all_vecs).var(axis=0).mean()
    print(f"\nPrediction variance across 4 sentences: {variance:.5f}")
    if variance > 1e-3:
        print("PASS: Predictions differ across inputs")
    else:
        print("FAIL: Predictions are nearly identical")

    # Directional checks
    vecs = np.array(all_vecs)
    checks = [
        ("Stress: exam > happy",   vecs[0][0] > vecs[1][0]),
        ("PA: happy > hopeless",   vecs[1][3] > vecs[2][3]),
        ("Dep: hopeless > happy",  vecs[2][2] > vecs[1][2]),
        ("Cog: confused < happy",  vecs[3][4] < vecs[1][4]),
    ]
    print("\nDirectional checks:")
    for name, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'}: {name}")


# ── GENERALIZATION TEST ──────────────────────────────────────
def generalization_test(model, tokenizer):
    print(f"\n{'='*52}")
    print("10-SENTENCE GENERALIZATION TEST")
    print(f"{'='*52}")
    sentences = [
        ("I have three exams tomorrow and haven't slept in two days.", "High Stress"),
        ("I keep worrying I will fail and disappoint everyone.",        "High Anxiety"),
        ("I got an A on my final project, my professor praised my work.","High Positive Affect"),
        ("I feel so sad and alone, nobody understands me.",             "High Depressive Affect"),
        ("I don't understand the lecture at all, everything is confusing.","Low Cognitive Clarity"),
        ("I have no energy or desire to study anymore.",                "Low Motivation"),
        ("None of my friends talk to me, I feel completely isolated.",  "Low Social Connectedness"),
        ("I'm excited about the new semester but nervous about workload.","Mixed Positive+Anxiety"),
        ("Today was a normal day, nothing special happened.",           "Neutral"),
        ("The deadline pressure is overwhelming, I can't think straight.","High Stress + Low Clarity"),
    ]
    for i,(sent,exp) in enumerate(sentences):
        cls, conf, vec, _ = predict_7d(model, tokenizer, sent)
        dominant = DIMS[int(np.argmax(vec))]
        print(f"\n[{i+1}] {sent}")
        print(f"     Class={cls}({conf:.0%})  Dominant={dominant}")
        print(f"     7D: {' '.join(f'{v:.3f}' for v in vec)}")
        print(f"     Expected: {exp}")


# ── RUN ──────────────────────────────────────────────────────
if __name__ == "__main__":
    model, tokenizer = main()
    sanity_test(model, tokenizer)
    generalization_test(model, tokenizer)

    # Quick demo
    for txt in [
        "I am so stressed about my exams, I cannot sleep at night.",
        "Today was amazing, I aced my presentation and feel wonderful.",
        "I feel completely empty and hopeless, nothing matters anymore.",
    ]:
        cls, conf, vec, probs = predict_7d(model, tokenizer, txt)
        format_output(txt, cls, conf, vec)

    print(f"\n\nDONE. Model saved to: {MODEL_OUT}")
    print("To use in backend: set KURAL_ROBERTA_MODEL_PATH to the model folder above.")
