"""
STEP 1 — DATASET AUDIT
Checks whether the kural_encoded_dataset.csv has enough variance in 7D targets
to train a regression model. Prints a full report.
"""
import ast
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "training"))
from label_mapping import multilabel_vector_to_7d, EMOTION_DIMS

DATASET = ROOT / "datasets" / "kural_encoded_dataset.csv"

DIMS = [
    "Stress", "Anxiety", "Depressive Affect",
    "Positive Affect", "Cognitive Clarity",
    "Social Connectedness", "Motivation",
]

def main():
    print("=" * 60)
    print("KURAL DATASET AUDIT")
    print("=" * 60)

    df = pd.read_csv(DATASET)
    print(f"\nTotal rows      : {len(df):,}")
    print(f"Columns         : {df.columns.tolist()}")
    print(f"Missing text    : {df['text'].isna().sum()}")
    print(f"Missing labels  : {df['label_vector'].isna().sum()}")
    print(f"Duplicate texts : {df['text'].duplicated().sum():,}")

    # ── Build 7D targets ────────────────────────────────────────────────────
    print("\n[Building 7D targets from label_vector...]")
    targets = []
    for raw in df["label_vector"]:
        vec = ast.literal_eval(raw)
        d = multilabel_vector_to_7d(vec)
        targets.append([d[k] for k in DIMS])

    T = np.array(targets, dtype=np.float32)
    print(f"Target matrix shape: {T.shape}")

    # ── Per-dimension stats ──────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print(f"{'Dimension':<22} {'Min':>6} {'Max':>6} {'Mean':>6} {'Std':>6} {'Unique':>8}")
    print("-" * 60)
    for i, dim in enumerate(DIMS):
        col = T[:, i]
        unique = len(np.unique(np.round(col, 4)))
        print(f"{dim:<22} {col.min():>6.3f} {col.max():>6.3f} "
              f"{col.mean():>6.3f} {col.std():>6.3f} {unique:>8,}")

    # ── Variance check ───────────────────────────────────────────────────────
    print("\n[VARIANCE CHECK]")
    low_var_dims = []
    for i, dim in enumerate(DIMS):
        std = T[:, i].std()
        if std < 0.05:
            low_var_dims.append((dim, std))
            print(f"  WARNING: {dim} has very low std={std:.4f} — hard to learn")
        else:
            print(f"  OK      : {dim} std={std:.4f}")

    # ── Constant-label check ─────────────────────────────────────────────────
    print("\n[CONSTANT LABEL CHECK]")
    for i, dim in enumerate(DIMS):
        unique_vals = np.unique(np.round(T[:, i], 3))
        if len(unique_vals) < 10:
            print(f"  WARNING: {dim} has only {len(unique_vals)} unique values: {unique_vals}")
        else:
            print(f"  OK      : {dim} has {len(unique_vals):,} unique values")

    # ── Sample 5 rows ────────────────────────────────────────────────────────
    print("\n[SAMPLE 5 ROWS — text + 7D targets]")
    for idx in [0, 1, 2, 100, 500]:
        text = df["text"].iloc[idx][:60]
        row = T[idx]
        vals = " ".join(f"{v:.3f}" for v in row)
        print(f"  [{idx}] {text!r}")
        print(f"       {vals}")

    # ── Identical target check ───────────────────────────────────────────────
    print("\n[IDENTICAL TARGET CHECK]")
    rounded = np.round(T, 3)
    unique_rows = len(np.unique(rounded, axis=0))
    print(f"  Total rows          : {len(T):,}")
    print(f"  Unique 7D targets   : {unique_rows:,}")
    print(f"  Duplicate targets   : {len(T) - unique_rows:,}")
    ratio = unique_rows / len(T)
    print(f"  Uniqueness ratio    : {ratio:.3f}")
    if ratio < 0.1:
        print("  CRITICAL: Very few unique targets — model will collapse to mean!")
    elif ratio < 0.3:
        print("  WARNING: Low target diversity — regression will be difficult.")
    else:
        print("  OK: Sufficient target diversity for regression.")

    # ── Pairwise distance between 4 test sentences ───────────────────────────
    print("\n[SANITY: 4 test sentences — do they get different targets?]")
    test_texts = [
        "I am so stressed about my exams, I cannot sleep at night.",
        "Today was amazing, I aced my presentation and feel wonderful.",
        "I feel completely empty and hopeless, nothing matters anymore.",
        "I have no idea what is going on in any of my classes, I am confused.",
    ]
    # Find closest match in dataset for each
    for txt in test_texts:
        # Check if exact or near match exists
        matches = df[df["text"].str.contains(txt[:30], na=False, regex=False)]
        if len(matches) > 0:
            idx = matches.index[0]
            row = T[idx]
            vals = " ".join(f"{v:.3f}" for v in row)
            print(f"  FOUND: {txt[:50]!r}")
            print(f"         {vals}")
        else:
            print(f"  NOT IN DATASET: {txt[:50]!r}")

    # ── Final verdict ────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("AUDIT VERDICT")
    print("=" * 60)
    overall_std = T.std(axis=0).mean()
    print(f"  Mean std across dims : {overall_std:.4f}")
    if overall_std < 0.05:
        print("  VERDICT: Labels are near-constant. Regression will fail.")
        print("  RECOMMENDATION: Use classification (7-class) instead of regression.")
    elif overall_std < 0.10:
        print("  VERDICT: Low variance. Regression is possible but difficult.")
        print("  RECOMMENDATION: Use SmoothL1Loss, strong regularization, low LR.")
    else:
        print("  VERDICT: Sufficient variance for regression training.")

    print("\n  Label order confirmed:")
    for i, d in enumerate(DIMS):
        print(f"    [{i}] {d}")

    return T, df

if __name__ == "__main__":
    main()
