"""
KURAL Full Evaluation Script — runs locally on your PC.
No Colab, no uploads needed.

Usage:
    cd E:/CapeStone
    python evaluation/run_eval.py

Output files saved to E:/CapeStone/evaluation/results/
    - eval_report.txt          full text report
    - eval_results.csv         per-sample predictions
    - confusion_matrices.png   emotion + burnout heatmaps
"""

import subprocess
import sys

# ── Step 1: Auto-install missing packages ────────────────────────────────────
REQUIRED = ["numpy", "pandas", "scikit-learn", "torch", "transformers", "matplotlib", "seaborn"]

print("=" * 60)
print("  KURAL Evaluation — checking dependencies...")
print("=" * 60)
for pkg in REQUIRED:
    try:
        __import__(pkg if pkg != "scikit-learn" else "sklearn")
    except ImportError:
        print(f"  Installing {pkg}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

# ── Step 2: Imports ──────────────────────────────────────────────────────────
import argparse
import ast
import os
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # no display needed
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    r2_score,
)

# ── Step 3: Paths ────────────────────────────────────────────────────────────
ROOT       = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "model" / "kural-roberta"
DATASET    = ROOT / "datasets" / "test.csv"
TRAIN_DIR  = ROOT / "training"
OUT_DIR    = ROOT / "evaluation" / "results"
OUT_DIR.mkdir(exist_ok=True)

sys.path.insert(0, str(TRAIN_DIR))

parser = argparse.ArgumentParser(description="Evaluate KURAL emotion and burnout predictions.")
parser.add_argument("--max-samples", type=int, default=None, help="Limit evaluation to the first N samples (CPU-safe mode).")
parser.add_argument("--batch-size", type=int, default=8, help="Batch size to use for CPU inference.")
args = parser.parse_args()

print(f"\n  Model  : {MODEL_PATH}")
print(f"  Dataset: {DATASET}")
print(f"  Output : {OUT_DIR}")
print(f"  CPU mode: max_samples={args.max_samples}, batch_size={args.batch_size}\n")

# Verify paths
for label, path in [("Model folder", MODEL_PATH), ("test.csv", DATASET), ("label_mapping.py", TRAIN_DIR / "label_mapping.py")]:
    if path.exists():
        print(f"  ✅ {label}")
    else:
        print(f"  ❌ MISSING — {path}")
        sys.exit(1)

# ── Step 4: Load label mapping ───────────────────────────────────────────────
from label_mapping import (
    multilabel_vector_to_7d,
    EMOTION_DIMS,
    GOEMOTIONS_LABELS,
    EMOTION_TO_7D,
)

SIMPLE_EMOTION_TO_7D = {
    "joy": EMOTION_TO_7D["joy"],
    "neutral": EMOTION_TO_7D["neutral"],
    "anger": EMOTION_TO_7D["anger"],
    "optimism": EMOTION_TO_7D["optimism"],
    "confusion": EMOTION_TO_7D["confusion"],
    "sadness": EMOTION_TO_7D["sadness"],
    "anxiety": EMOTION_TO_7D["fear"],
}

_GE_TO_SIMPLE = {
    "joy": "joy", "excitement": "joy", "amusement": "joy", "love": "joy",
    "gratitude": "joy", "pride": "joy", "relief": "joy", "admiration": "joy",
    "optimism": "optimism",
    "sadness": "sadness", "grief": "sadness", "remorse": "sadness", "disappointment": "sadness",
    "anger": "anger", "annoyance": "anger", "disgust": "anger",
    "fear": "anxiety", "nervousness": "anxiety",
    "confusion": "confusion",
    "neutral": "neutral", "approval": "neutral", "disapproval": "neutral",
    "caring": "neutral", "curiosity": "neutral", "desire": "neutral",
    "realization": "neutral", "surprise": "neutral", "embarrassment": "neutral",
}

def dominant_simple_label(vec):
    indices = [i for i, v in enumerate(vec) if v == 1]
    if not indices:
        return "neutral"
    return _GE_TO_SIMPLE.get(GOEMOTIONS_LABELS[indices[0]], "neutral")

# ── Step 5: Load test.csv ────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  Loading test.csv...")
print("=" * 60)

df = pd.read_csv(DATASET)
if args.max_samples is not None:
    df = df.head(args.max_samples)
    print(f"  ⚠️  Running quick evaluation on the first {len(df)} samples only")

texts, targets, true_labels = [], [], []

for _, row in df.iterrows():
    vec = ast.literal_eval(row["label_vector"])
    d7  = multilabel_vector_to_7d(vec)
    targets.append([d7[k] for k in EMOTION_DIMS])
    texts.append(str(row["text"]))
    true_labels.append(dominant_simple_label(vec))

targets = np.array(targets, dtype=np.float32)
print(f"  ✅ {len(texts)} samples loaded")
print(f"  Label distribution: {Counter(true_labels).most_common()}")

# ── Step 6: Load model and run inference ─────────────────────────────────────
print("\n" + "=" * 60)
print("  Loading fine-tuned RoBERTa model...")
print("=" * 60)

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained(str(MODEL_PATH))
model     = AutoModelForSequenceClassification.from_pretrained(str(MODEL_PATH))
model.eval()
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)
print(f"  ✅ Model loaded on: {device}")
print(f"  num_labels={model.config.num_labels}  problem_type={model.config.problem_type}")

BATCH_SIZE = args.batch_size
all_preds  = []
print(f"\n  Running inference on {len(texts)} samples (batch={BATCH_SIZE})...")

for i in range(0, len(texts), BATCH_SIZE):
    batch = texts[i: i + BATCH_SIZE]
    enc   = tokenizer(batch, truncation=True, max_length=128, padding=True, return_tensors="pt")
    enc   = {k: v.to(device) for k, v in enc.items()}
    with torch.no_grad():
        logits = model(**enc).logits.cpu().numpy()
    # This checkpoint is a 7-class classifier: convert logits to probabilities
    # before projecting them into the 7D emotional state.
    logits = logits - logits.max(axis=1, keepdims=True)
    probabilities = np.exp(logits)
    all_preds.append(probabilities / probabilities.sum(axis=1, keepdims=True))
    done = min(i + BATCH_SIZE, len(texts))
    print(f"  [{done}/{len(texts)}]", end="\r")

class_probs = np.vstack(all_preds)
model_labels = [model.config.id2label[i] for i in range(model.config.num_labels)]
mapping = np.array([SIMPLE_EMOTION_TO_7D[label] for label in model_labels], dtype=np.float32)
preds = np.clip(class_probs @ mapping, 0.0, 1.0)
print(f"\n  ✅ Inference complete. Class probabilities: {class_probs.shape}; 7D state: {preds.shape}")

# ── Step 7: Derive emotion labels (same as pipeline._label_from_7d) ──────────
ANCHORS = {
    "stress":     [0.85, 0.60, 0.40, 0.10, 0.30, 0.25, 0.25],
    "anxiety":    [0.55, 0.90, 0.45, 0.10, 0.25, 0.20, 0.20],
    "sadness":    [0.40, 0.45, 0.80, 0.10, 0.25, 0.20, 0.15],
    "loneliness": [0.35, 0.40, 0.55, 0.10, 0.30, 0.05, 0.15],
    "confusion":  [0.40, 0.45, 0.25, 0.20, 0.10, 0.30, 0.20],
    "anger":      [0.80, 0.50, 0.30, 0.10, 0.30, 0.20, 0.30],
    "joy":        [0.05, 0.05, 0.00, 0.90, 0.60, 0.65, 0.75],
    "optimism":   [0.05, 0.10, 0.00, 0.70, 0.60, 0.50, 0.75],
    "neutral":    [0.25, 0.25, 0.20, 0.45, 0.50, 0.40, 0.45],
}

def label_from_7d(scores):
    s, a, dep = float(scores[0]), float(scores[1]), float(scores[2])
    neg_mean  = (s + a + dep) / 3.0
    pos_mean  = float((scores[3] + scores[6]) / 2.0)
    if neg_mean > 0.55 and neg_mean > pos_mean:
        if dep - s >= 0.08 and dep - a >= 0.08:
            return "sadness"
        if a - s >= 0.05:
            return "anxiety"
        return "stress"
    std = scores.std()
    if std < 1e-6:
        return "neutral"
    z = (scores - scores.mean()) / std
    best_label, best_sim = "neutral", -999.0
    for label, anchor in ANCHORS.items():
        a_vec = np.array(anchor)
        a_z   = (a_vec - a_vec.mean()) / (a_vec.std() + 1e-9)
        sim   = float(np.dot(z, a_z))
        if sim > best_sim:
            best_sim, best_label = sim, label
    return best_label

def burnout_level(scores):
    s, a, dep, pos, clar, soc, mot = [float(x) for x in scores]
    score = (s * 0.35 + a * 0.30 + dep * 0.35) * 0.45 + \
            ((1 - pos) * 0.25 + (1 - mot) * 0.25 +
             (1 - soc) * 0.20 + (1 - clar) * 0.15) * 0.30 + 0.05
    score = float(np.clip(score, 0.0, 1.0))
    if score < 0.35: return "Low",      score
    if score < 0.7: return "Medium",   score
    return "High", score

pred_labels   = [label_from_7d(preds[i])     for i in range(len(preds))]
pred_burnout  = [burnout_level(preds[i])[0]   for i in range(len(preds))]
true_burnout  = [burnout_level(targets[i])[0] for i in range(len(targets))]
pred_b_scores = [burnout_level(preds[i])[1]   for i in range(len(preds))]
true_b_scores = [burnout_level(targets[i])[1] for i in range(len(targets))]

# ── Step 8: Build report ─────────────────────────────────────────────────────
all_labels_sorted = sorted(set(true_labels) | set(pred_labels))
lines = []

def log(text=""):
    print(text)
    lines.append(text)

log("=" * 60)
log("  KURAL EVALUATION REPORT")
log(f"  Dataset : {DATASET.name}  ({len(texts)} samples)")
log(f"  Model   : {MODEL_PATH.name}")
log(f"  Device  : {device}")
log("=" * 60)

# 7D Regression
log("\n── 7D REGRESSION QUALITY ──")
log(f"  {'Dimension':<25} {'RMSE':>8} {'MAE':>8} {'R²':>8}  Status")
log("  " + "-" * 64)
for i, dim in enumerate(EMOTION_DIMS):
    rmse = float(np.sqrt(np.mean((preds[:, i] - targets[:, i]) ** 2)))
    mae  = float(np.mean(np.abs(preds[:, i] - targets[:, i])))
    r2   = float(r2_score(targets[:, i], preds[:, i]))
    flag = "✅ Good" if rmse < 0.12 else ("⚠️  OK" if rmse < 0.18 else "❌ High")
    log(f"  {dim:<25} {rmse:>8.4f} {mae:>8.4f} {r2:>8.4f}  {flag}")
overall_rmse = float(np.sqrt(np.mean((preds - targets) ** 2)))
overall_mae = float(np.mean(np.abs(preds - targets)))
overall_r2 = float(r2_score(targets, preds, multioutput="variance_weighted"))
agreement_score = float(np.clip(1.0 - overall_mae, 0.0, 1.0))
tolerance = 0.20
tolerance_agreement = float(np.mean(np.abs(preds - targets) <= tolerance))
log(f"  {'Overall':<25} {overall_rmse:>8.4f} {overall_mae:>8.4f} {overall_r2:>8.4f}")
log("\n── 7D AGREEMENT METRICS ──")
log(f"  Mean Agreement Score (1 - MAE) : {agreement_score * 100:.1f}%")
log(f"  Within ±{tolerance:.2f} Agreement      : {tolerance_agreement * 100:.1f}%")
log(f"  Variance-weighted R²            : {overall_r2:.4f}")
log("  Note: Agreement is not classification accuracy; it measures distance from the target 7D vector.")

# Emotion accuracy
correct   = sum(p == t for p, t in zip(pred_labels, true_labels))
label_acc = correct / len(true_labels) * 100
macro_f1  = f1_score(true_labels, pred_labels, average="macro",    zero_division=0)
wt_f1     = f1_score(true_labels, pred_labels, average="weighted", zero_division=0)
macro_p   = precision_score(true_labels, pred_labels, average="macro", zero_division=0)
macro_r   = recall_score(true_labels, pred_labels, average="macro",    zero_division=0)

log("\n── EMOTION LABEL ACCURACY ──")
log(f"  Overall Accuracy : {correct}/{len(true_labels)} = {label_acc:.1f}%")
log(f"  Macro F1         : {macro_f1:.4f}")
log(f"  Weighted F1      : {wt_f1:.4f}")
log(f"  Macro Precision  : {macro_p:.4f}")
log(f"  Macro Recall     : {macro_r:.4f}")
log("  (55–75% accuracy is expected — GoEmotions→simple mapping is lossy)")

log("\n── PER-CLASS BREAKDOWN ──")
log(classification_report(true_labels, pred_labels, labels=all_labels_sorted, zero_division=0))

# Burnout accuracy
b_correct = sum(p == t for p, t in zip(pred_burnout, true_burnout))
b_acc     = b_correct / len(true_burnout) * 100
b_rmse    = float(np.sqrt(np.mean((np.array(pred_b_scores) - np.array(true_b_scores)) ** 2)))

log("── BURNOUT LEVEL ACCURACY ──")
log(f"  Overall Accuracy : {b_correct}/{len(true_burnout)} = {b_acc:.1f}%")
log(f"  Burnout Score RMSE: {b_rmse:.4f}")
log(classification_report(true_burnout, pred_burnout, zero_division=0))

# Error patterns
misclassified = [
    {"text": texts[i], "true": true_labels[i], "pred": pred_labels[i]}
    for i in range(len(texts)) if pred_labels[i] != true_labels[i]
]
log(f"── TOP 10 ERROR PATTERNS (true → predicted) ──")
error_pairs = Counter((m["true"], m["pred"]) for m in misclassified)
for (t, p), count in error_pairs.most_common(10):
    log(f"  {t:<12} → {p:<12}  {count} times")

log("\n── 5 SAMPLE MISCLASSIFIED TEXTS ──")
for m in misclassified[:5]:
    log(f"\n  Text      : {m['text'][:90]}")
    log(f"  True      : {m['true']}")
    log(f"  Predicted : {m['pred']}")

# ── Step 9: Save text report ─────────────────────────────────────────────────
report_path = OUT_DIR / "eval_report.txt"
report_path.write_text("\n".join(lines), encoding="utf-8")
print(f"\n  ✅ Report saved → {report_path}")

# ── Step 10: Save CSV ────────────────────────────────────────────────────────
results_df = pd.DataFrame({
    "text":          texts,
    "true_emotion":  true_labels,
    "pred_emotion":  pred_labels,
    "correct":       [p == t for p, t in zip(pred_labels, true_labels)],
    "true_burnout":  true_burnout,
    "pred_burnout":  pred_burnout,
    "pred_burnout_score": pred_b_scores,
    "true_burnout_score": true_b_scores,
    **{f"pred_{EMOTION_DIMS[i]}": preds[:, i].tolist() for i in range(7)},
    **{f"true_{EMOTION_DIMS[i]}": targets[:, i].tolist() for i in range(7)},
})
csv_path = OUT_DIR / "eval_results.csv"
results_df.to_csv(csv_path, index=False)
print(f"  ✅ CSV saved     → {csv_path}")

# ── Step 11: Confusion matrix plots ─────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(18, 7))

cm_e = confusion_matrix(true_labels, pred_labels, labels=all_labels_sorted)
sns.heatmap(cm_e, annot=True, fmt="d", xticklabels=all_labels_sorted,
            yticklabels=all_labels_sorted, cmap="Blues", ax=axes[0])
axes[0].set_title("Emotion Label Confusion Matrix")
axes[0].set_xlabel("Predicted")
axes[0].set_ylabel("True")

b_levels = ["Low", "Medium", "High"]
cm_b = confusion_matrix(true_burnout, pred_burnout, labels=b_levels)
sns.heatmap(cm_b, annot=True, fmt="d", xticklabels=b_levels,
            yticklabels=b_levels, cmap="Oranges", ax=axes[1])
axes[1].set_title("Burnout Level Confusion Matrix")
axes[1].set_xlabel("Predicted")
axes[1].set_ylabel("True")

plt.tight_layout()
img_path = OUT_DIR / "confusion_matrices.png"
plt.savefig(img_path, dpi=150)
plt.close()
print(f"  ✅ Charts saved  → {img_path}")

print("\n" + "=" * 60)
print("  EVALUATION COMPLETE")
print(f"  Emotion Accuracy : {label_acc:.1f}%")
print(f"  Burnout Accuracy : {b_acc:.1f}%")
print(f"  7D Agreement     : {agreement_score * 100:.1f}% (1 - MAE)")
print(f"  7D R²            : {overall_r2:.4f}")
print(f"  Overall RMSE     : {overall_rmse:.4f}")
print(f"  All results in   : {OUT_DIR}")
print("=" * 60)
