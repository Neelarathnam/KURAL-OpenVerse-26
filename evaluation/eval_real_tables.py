"""
KURAL Real Evaluation — Tables 1, 2, 3, 5
Splits kural_merged_dataset.csv with the same seed as training,
runs model/kural-roberta, and prints publication-ready numbers.

Usage:
    cd e:\\CapeStone
    python evaluation\\eval_real_tables.py
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "model" / "kural-roberta"
DATASET    = ROOT / "datasets" / "kural_merged_dataset.csv"
OUT_DIR    = ROOT / "evaluation" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

LABELS = ["joy", "neutral", "anger", "optimism", "confusion", "sadness", "anxiety"]
POLARITY = {
    "joy": "positive", "optimism": "positive",
    "anger": "negative", "sadness": "negative",
    "anxiety": "negative", "confusion": "negative",
    "neutral": "neutral",
}
HIGH_RISK_EMOTIONS = {"anger", "sadness", "anxiety", "confusion"}

# ── 1. Load & split dataset ──────────────────────────────────────────────────
print("Loading dataset...")
df = pd.read_csv(DATASET)
df = df[df["label"].isin(LABELS)].dropna(subset=["text", "label"])
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# 80/10/10 split — same seed as training
n = len(df)
train_end = int(n * 0.80)
val_end   = int(n * 0.90)
test_df   = df.iloc[val_end:].reset_index(drop=True)

print(f"Test set: {len(test_df):,} samples")
print("Distribution:", Counter(test_df["label"]))

texts      = test_df["text"].astype(str).tolist()
true_labels = test_df["label"].tolist()

# ── 2. Run model inference ───────────────────────────────────────────────────
print("\nLoading model from", MODEL_PATH, "...")
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

tokenizer = AutoTokenizer.from_pretrained(str(MODEL_PATH))
model     = AutoModelForSequenceClassification.from_pretrained(str(MODEL_PATH))
model.eval()
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)
print(f"Device: {device}")

BATCH = 32
pred_labels = []
all_probs   = []

for i in range(0, len(texts), BATCH):
    batch = texts[i: i + BATCH]
    enc   = tokenizer(batch, truncation=True, max_length=256,
                      padding=True, return_tensors="pt")
    enc   = {k: v.to(device) for k, v in enc.items()}
    with torch.no_grad():
        logits = model(**enc).logits.cpu().numpy()
    probs = np.exp(logits) / np.exp(logits).sum(axis=1, keepdims=True)
    ids   = np.argmax(logits, axis=-1)
    pred_labels.extend(model.config.id2label[int(j)] for j in ids)
    all_probs.extend(probs.tolist())
    if (i // BATCH) % 20 == 0:
        print(f"  [{i}/{len(texts)}]", end="\r")

print(f"\nInference done. {len(pred_labels)} predictions.")

# ── helpers ──────────────────────────────────────────────────────────────────
def per_class_metrics(true, pred, labels):
    tc, pc = Counter(true), Counter(pred)
    rows = []
    for lbl in labels:
        tp = sum(p == t == lbl for p, t in zip(pred, true))
        fp = pc[lbl] - tp
        fn = tc[lbl] - tp
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec  = tp / (tp + fn) if (tp + fn) else 0.0
        f1   = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        rows.append({"label": lbl, "precision": prec, "recall": rec,
                     "f1": f1, "support": tc[lbl]})
    return rows

def macro_f1(rows):
    return np.mean([r["f1"] for r in rows])

def accuracy(true, pred):
    return sum(p == t for p, t in zip(pred, true)) / len(true)

# ── TABLE 1: 7-class ─────────────────────────────────────────────────────────
print("\n" + "=" * 62)
print("TABLE 1 — Emotion Classification (7-class)")
print("=" * 62)
acc1  = accuracy(true_labels, pred_labels)
rows1 = per_class_metrics(true_labels, pred_labels, LABELS)
mf1   = macro_f1(rows1)
print(f"{'Label':<12} {'Prec':>8} {'Rec':>8} {'F1':>8} {'Support':>9}")
print("-" * 50)
for r in rows1:
    print(f"{r['label']:<12} {r['precision']:>8.3f} {r['recall']:>8.3f} {r['f1']:>8.3f} {r['support']:>9,}")
print("-" * 50)
print(f"{'Accuracy':<12} {acc1:>8.3f}   ({acc1*100:.2f}%)")
print(f"{'Macro F1':<12} {mf1:>8.3f}")

# ── TABLE 5: per-class F1 (same data, formatted for paper) ───────────────────
print("\n" + "=" * 62)
print("TABLE 5 — Per-class F1 (paper format)")
print("=" * 62)
print(f"{'Emotion':<12} {'Precision':>10} {'Recall':>8} {'F1':>8}")
print("-" * 42)
for r in rows1:
    print(f"{r['label']:<12} {r['precision']:>10.2f} {r['recall']:>8.2f} {r['f1']:>8.2f}")

# ── TABLE 2: Polarity (3-class) ───────────────────────────────────────────────
print("\n" + "=" * 62)
print("TABLE 2 — Emotion Polarity (3-class)")
print("=" * 62)
true_pol = [POLARITY[l] for l in true_labels]
pred_pol = [POLARITY.get(l, "neutral") for l in pred_labels]
acc2  = accuracy(true_pol, pred_pol)
rows2 = per_class_metrics(true_pol, pred_pol, ["positive", "negative", "neutral"])
mf2   = macro_f1(rows2)
print(f"{'Label':<12} {'Prec':>8} {'Rec':>8} {'F1':>8} {'Support':>9}")
print("-" * 50)
for r in rows2:
    print(f"{r['label']:<12} {r['precision']:>8.3f} {r['recall']:>8.3f} {r['f1']:>8.3f} {r['support']:>9,}")
print("-" * 50)
print(f"{'Accuracy':<12} {acc2:>8.3f}   ({acc2*100:.2f}%)")
print(f"{'Macro F1':<12} {mf2:>8.3f}")

# ── TABLE 3: Burnout binary (high-risk emotions vs rest) ─────────────────────
print("\n" + "=" * 62)
print("TABLE 3 — Burnout Risk Detection (binary)")
print("  High-risk: anger, sadness, anxiety, confusion")
print("  Low-risk : joy, neutral, optimism")
print("=" * 62)
true_bin = [1 if l in HIGH_RISK_EMOTIONS else 0 for l in true_labels]
pred_bin = [1 if l in HIGH_RISK_EMOTIONS else 0 for l in pred_labels]

# AUC-ROC using summed probability of high-risk classes
label_list = list(model.config.id2label.values())
high_ids   = [i for i, l in model.config.id2label.items() if l in HIGH_RISK_EMOTIONS]
risk_scores = [sum(p[i] for i in high_ids) for p in all_probs]

from sklearn.metrics import roc_auc_score, precision_score, recall_score, f1_score
auc  = roc_auc_score(true_bin, risk_scores)
prec = precision_score(true_bin, pred_bin, zero_division=0)
rec  = recall_score(true_bin, pred_bin, zero_division=0)
f1b  = f1_score(true_bin, pred_bin, zero_division=0)
acc3 = accuracy(true_bin, pred_bin)

print(f"AUC-ROC   : {auc:.4f}")
print(f"Precision : {prec:.4f}")
print(f"Recall    : {rec:.4f}")
print(f"F1        : {f1b:.4f}")
print(f"Accuracy  : {acc3:.4f}  ({acc3*100:.2f}%)")
print(f"Class dist: high-risk={sum(true_bin):,}  low-risk={len(true_bin)-sum(true_bin):,}")

# ── Save confusion matrix ─────────────────────────────────────────────────────
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n = len(LABELS)
    l2i = {l: i for i, l in enumerate(LABELS)}
    cm  = np.zeros((n, n), dtype=int)
    for t, p in zip(true_labels, pred_labels):
        if t in l2i and p in l2i:
            cm[l2i[t]][l2i[p]] += 1
    cm_norm = cm.astype(float) / (cm.sum(axis=1, keepdims=True) + 1e-9)

    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.imshow(cm_norm, cmap="Blues", vmin=0, vmax=1)
    plt.colorbar(im, ax=ax)
    ax.set_xticks(range(n)); ax.set_yticks(range(n))
    ax.set_xticklabels(LABELS, rotation=45, ha="right", fontsize=10)
    ax.set_yticklabels(LABELS, fontsize=10)
    ax.set_xlabel("Predicted"); ax.set_ylabel("True")
    ax.set_title("KURAL RoBERTa-large — Confusion Matrix (held-out test)", fontweight="bold")
    for i in range(n):
        for j in range(n):
            c = "white" if cm_norm[i, j] > 0.5 else "black"
            ax.text(j, i, f"{cm_norm[i,j]:.2f}\n({cm[i,j]})",
                    ha="center", va="center", fontsize=8, color=c)
    plt.tight_layout()
    out_cm = OUT_DIR / "confusion_matrix_real.png"
    plt.savefig(out_cm, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"\nConfusion matrix saved → {out_cm}")
except ImportError:
    print("\n(matplotlib not available — skipping confusion matrix)")

# ── Final summary ─────────────────────────────────────────────────────────────
print("\n" + "=" * 62)
print("PAPER SUMMARY")
print("=" * 62)
print(f"Table 1 — 7-class  : Accuracy={acc1*100:.2f}%  Macro-F1={mf1:.3f}")
print(f"Table 2 — Polarity : Accuracy={acc2*100:.2f}%  Macro-F1={mf2:.3f}")
print(f"Table 3 — Burnout  : AUC-ROC={auc:.3f}  Precision={prec:.3f}  Recall={rec:.3f}")
print(f"Table 5 — Per-class F1 above")
