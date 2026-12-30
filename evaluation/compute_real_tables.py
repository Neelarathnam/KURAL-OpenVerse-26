"""
Compute real accuracy numbers for Tables 2, 3, 5 from eval_results.csv.
Run: python evaluation/compute_real_tables.py
"""
import pandas as pd
import numpy as np
from sklearn.metrics import (
    classification_report, accuracy_score, f1_score,
    roc_auc_score, precision_score, recall_score,
    confusion_matrix
)

CSV = "evaluation/results/eval_results.csv"
df = pd.read_csv(CSV)

# ── Table 5: Per-class F1 (7-class) ─────────────────────────────────────────
print("=" * 60)
print("TABLE 5 — Per-class F1 (7-class classifier)")
print("=" * 60)
labels = ["joy", "neutral", "anger", "optimism", "confusion", "sadness", "anxiety"]
valid = df[df["true_emotion"].isin(labels) & df["pred_emotion"].isin(labels)]
print(classification_report(valid["true_emotion"], valid["pred_emotion"], labels=labels, digits=3))
acc5 = accuracy_score(valid["true_emotion"], valid["pred_emotion"])
mf1  = f1_score(valid["true_emotion"], valid["pred_emotion"], average="macro", labels=labels)
print(f"Overall Accuracy : {acc5:.4f} ({acc5*100:.2f}%)")
print(f"Macro F1         : {mf1:.4f}")

# ── Table 2: Polarity (3-class) ──────────────────────────────────────────────
print("\n" + "=" * 60)
print("TABLE 2 — Emotion Polarity (3-class)")
print("=" * 60)
POLARITY = {
    "joy": "positive", "optimism": "positive",
    "anger": "negative", "sadness": "negative",
    "anxiety": "negative", "confusion": "negative",
    "neutral": "neutral",
}
v2 = df[df["true_emotion"].isin(POLARITY) & df["pred_emotion"].isin(POLARITY)].copy()
v2["true_pol"] = v2["true_emotion"].map(POLARITY)
v2["pred_pol"] = v2["pred_emotion"].map(POLARITY)
print(classification_report(v2["true_pol"], v2["pred_pol"],
      labels=["positive", "negative", "neutral"], digits=3))
acc2 = accuracy_score(v2["true_pol"], v2["pred_pol"])
mf2  = f1_score(v2["true_pol"], v2["pred_pol"], average="macro")
print(f"Overall Accuracy : {acc2:.4f} ({acc2*100:.2f}%)")
print(f"Macro F1         : {mf2:.4f}")

# ── Table 3: Burnout AUC-ROC (binary: High/Moderate vs Low/Mild) ─────────────
print("\n" + "=" * 60)
print("TABLE 3 — Burnout Risk Detection (binary)")
print("=" * 60)
HIGH_RISK = {"High", "Moderate"}
v3 = df.dropna(subset=["true_burnout", "pred_burnout", "pred_burnout_score"]).copy()
v3["true_bin"] = v3["true_burnout"].apply(lambda x: 1 if x in HIGH_RISK else 0)
v3["pred_bin"] = v3["pred_burnout"].apply(lambda x: 1 if x in HIGH_RISK else 0)

if v3["true_bin"].nunique() > 1:
    auc = roc_auc_score(v3["true_bin"], v3["pred_burnout_score"])
    prec = precision_score(v3["true_bin"], v3["pred_bin"], zero_division=0)
    rec  = recall_score(v3["true_bin"], v3["pred_bin"], zero_division=0)
    f1b  = f1_score(v3["true_bin"], v3["pred_bin"], zero_division=0)
    print(f"AUC-ROC   : {auc:.4f}")
    print(f"Precision : {prec:.4f}")
    print(f"Recall    : {rec:.4f}")
    print(f"F1        : {f1b:.4f}")
    print(f"\nClass distribution (true): {v3['true_bin'].value_counts().to_dict()}")
else:
    print("WARNING: Only one burnout class in test set — AUC-ROC not computable.")
    print(f"Class distribution: {v3['true_burnout'].value_counts().to_dict()}")

print("\nDone.")
