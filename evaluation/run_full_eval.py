"""
KURAL — Full evaluation pipeline.

Produces a clean train/val/test split from the raw dataset, then runs:
  1. Baseline inference (raw logits, max_length=128)
  2. Calibrated inference (logit bias fitted on val only)
  3. Per-class threshold optimisation (fitted on val only)

The test set is NEVER used for fitting — only for final reporting.

Usage:
    cd backend
    python ../evaluation/run_full_eval.py

Outputs:
    evaluation/results/full_eval_report.txt
    evaluation/results/confusion_matrix_baseline.png
    evaluation/results/confusion_matrix_calibrated.png
    model/kural-roberta/calibration.json   (if calibration improves val F1)
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

MODEL_PATH = ROOT / "model" / "kural-roberta"
DATASET    = ROOT / "datasets" / "kural_clean_dataset.csv"
OUT_DIR    = ROOT / "evaluation" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

LABELS     = ["joy", "neutral", "anger", "optimism", "confusion", "sadness", "anxiety"]
LABEL2ID   = {l: i for i, l in enumerate(LABELS)}
MAX_LENGTH = 128   # MUST match training

# ── reproducibility ──────────────────────────────────────────────────────────
SEED = 42


def load_dataset() -> pd.DataFrame:
    df = pd.read_csv(DATASET)[["text", "label"]].dropna()
    df["text"]  = df["text"].astype(str)
    df = df[df["label"].isin(LABELS)].reset_index(drop=True)
    # De-duplicate on (text, label) — keep one row per unique pair
    df = df.drop_duplicates(subset=["text", "label"]).reset_index(drop=True)
    print(f"[data] Loaded {len(df):,} unique (text, label) rows")
    print("[data] Class distribution:")
    for l in LABELS:
        print(f"  {l:<12} {(df['label']==l).sum():>6,}")
    return df


def make_splits(df: pd.DataFrame):
    """Load the immutable split created alongside the trained model.

    A newly generated split is not valid for evaluating an existing model,
    because its training data and external-data snapshot may differ.
    """
    splits_dir = ROOT / "datasets" / "splits"
    splits_dir.mkdir(parents=True, exist_ok=True)

    split_paths = {
        "train": splits_dir / "train.csv",
        "val": splits_dir / "val.csv",
        "test": splits_dir / "test.csv",
    }
    if not all(path.exists() for path in split_paths.values()):
        raise FileNotFoundError(
            "The model-specific frozen split is missing. Copy train.csv, val.csv, "
            "and test.csv from the same training run into datasets/splits/; "
            "do not generate a new split for evaluating an existing model."
        )

    train = pd.read_csv(split_paths["train"])
    val = pd.read_csv(split_paths["val"])
    test = pd.read_csv(split_paths["test"])
    expected_rows = len(train) + len(val) + len(test)
    if expected_rows == 0 or not set(train["label"]).issubset(LABELS):
        raise RuntimeError("Frozen split is malformed or contains unknown labels.")

    print(
        f"\n[split] Reusing model-specific frozen split: "
        f"Train={len(train):,}  Val={len(val):,}  Test={len(test):,}"
    )

    print(f"\n[split] Train={len(train):,}  Val={len(val):,}  Test={len(test):,}")
    return train, val, test


def get_logits(texts: list[str], batch_size: int = 32) -> np.ndarray:
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(str(MODEL_PATH))
    model     = AutoModelForSequenceClassification.from_pretrained(str(MODEL_PATH))
    device    = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device).eval()

    all_logits = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i: i + batch_size]
        enc   = tokenizer(batch, truncation=True, max_length=MAX_LENGTH,
                          padding=True, return_tensors="pt")
        enc   = {k: v.to(device) for k, v in enc.items()}
        with torch.no_grad():
            all_logits.append(model(**enc).logits.cpu().numpy())
        if i % (batch_size * 10) == 0:
            print(f"  [{i}/{len(texts)}]", end="\r")
    print()
    return np.concatenate(all_logits)


def softmax(x: np.ndarray) -> np.ndarray:
    e = np.exp(x - x.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


def compute_metrics(true_ids: np.ndarray, pred_ids: np.ndarray) -> dict:
    correct = (pred_ids == true_ids).sum()
    acc     = correct / len(true_ids)
    counts  = Counter(true_ids.tolist())
    f1s, precs, recs, weights = [], [], [], []
    per_class = {}
    for i, label in enumerate(LABELS):
        tp = int(((pred_ids == i) & (true_ids == i)).sum())
        fp = int(((pred_ids == i) & (true_ids != i)).sum())
        fn = int(((pred_ids != i) & (true_ids == i)).sum())
        p  = tp / (tp + fp) if (tp + fp) else 0.0
        r  = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * p * r / (p + r) if (p + r) else 0.0
        f1s.append(f1); precs.append(p); recs.append(r)
        weights.append(counts[i])
        per_class[label] = {"precision": round(p,3), "recall": round(r,3),
                            "f1": round(f1,3), "support": counts[i]}
    macro_f1    = float(np.mean(f1s))
    weighted_f1 = float(np.average(f1s, weights=weights))
    macro_prec  = float(np.mean(precs))
    macro_rec   = float(np.mean(recs))
    return {
        "accuracy":     round(acc * 100, 2),
        "macro_f1":     round(macro_f1, 4),
        "weighted_f1":  round(weighted_f1, 4),
        "macro_prec":   round(macro_prec, 4),
        "macro_rec":    round(macro_rec, 4),
        "per_class":    per_class,
    }


def fit_logit_bias(logits: np.ndarray, true_ids: np.ndarray,
                   objective: str = "macro_f1") -> np.ndarray:
    """Coordinate-descent logit bias fitted on validation data only."""
    bias = np.zeros(logits.shape[1], dtype=np.float32)

    def score(b: np.ndarray) -> float:
        preds = np.argmax(logits + b, axis=1)
        m = compute_metrics(true_ids, preds)
        return m[objective]

    best = score(bias)
    for step in (0.5, 0.1, 0.02):
        improved = True
        while improved:
            improved = False
            for c in range(logits.shape[1]):
                for delta in (-step, step):
                    cand = bias.copy(); cand[c] += delta
                    s = score(cand)
                    if s > best + 1e-7:
                        best = s; bias[c] = cand[c]; improved = True
    return bias


def fit_thresholds(probs: np.ndarray, true_ids: np.ndarray) -> np.ndarray:
    """Per-class probability threshold fitted on validation data only.

    For each class we find the threshold t such that we predict class c when
    probs[:,c] >= t AND probs[:,c] is the argmax.  This is a simple
    one-vs-rest confidence gate that can recover minority classes.
    Returns thresholds array of shape (n_classes,).
    """
    n_classes = probs.shape[1]
    thresholds = np.full(n_classes, 0.0, dtype=np.float32)

    def score_with_thresholds(t: np.ndarray) -> float:
        # Predict: argmax, but only if that class's prob >= its threshold
        pred = np.argmax(probs, axis=1)
        for i in range(len(pred)):
            if probs[i, pred[i]] < t[pred[i]]:
                # Fall back to second-best class that clears its threshold
                order = np.argsort(probs[i])[::-1]
                for c in order:
                    if probs[i, c] >= t[c]:
                        pred[i] = c
                        break
        return compute_metrics(true_ids, pred)["macro_f1"]

    best = score_with_thresholds(thresholds)
    for c in range(n_classes):
        for t_val in np.arange(0.05, 0.80, 0.05):
            cand = thresholds.copy(); cand[c] = t_val
            s = score_with_thresholds(cand)
            if s > best + 1e-7:
                best = s; thresholds[c] = t_val
    return thresholds


def apply_thresholds(probs: np.ndarray, thresholds: np.ndarray) -> np.ndarray:
    pred = np.argmax(probs, axis=1)
    for i in range(len(pred)):
        if probs[i, pred[i]] < thresholds[pred[i]]:
            order = np.argsort(probs[i])[::-1]
            for c in order:
                if probs[i, c] >= thresholds[c]:
                    pred[i] = c
                    break
    return pred


def save_confusion_matrix(true_ids, pred_ids, title: str, path: Path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        n  = len(LABELS)
        cm = np.zeros((n, n), dtype=int)
        for t, p in zip(true_ids, pred_ids):
            cm[t][p] += 1
        cm_norm = cm.astype(float) / (cm.sum(axis=1, keepdims=True) + 1e-9)

        fig, ax = plt.subplots(figsize=(8, 6))
        im = ax.imshow(cm_norm, cmap="Blues", vmin=0, vmax=1)
        plt.colorbar(im, ax=ax)
        ax.set_xticks(range(n)); ax.set_yticks(range(n))
        ax.set_xticklabels(LABELS, rotation=45, ha="right", fontsize=10)
        ax.set_yticklabels(LABELS, fontsize=10)
        ax.set_xlabel("Predicted"); ax.set_ylabel("True")
        ax.set_title(title, fontsize=11, fontweight="bold")
        for i in range(n):
            for j in range(n):
                color = "white" if cm_norm[i, j] > 0.5 else "black"
                ax.text(j, i, f"{cm_norm[i,j]:.2f}\n({cm[i,j]})",
                        ha="center", va="center", fontsize=8, color=color)
        plt.tight_layout()
        plt.savefig(path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"  Confusion matrix -> {path}")
    except ImportError:
        print("  (matplotlib not available — skipping confusion matrix)")


def print_metrics(name: str, m: dict, file=None):
    lines = [
        f"\n{'='*60}",
        f"  {name}",
        f"{'='*60}",
        f"  Accuracy    : {m['accuracy']:.2f}%",
        f"  Macro F1    : {m['macro_f1']:.4f}",
        f"  Weighted F1 : {m['weighted_f1']:.4f}",
        f"  Macro Prec  : {m['macro_prec']:.4f}",
        f"  Macro Rec   : {m['macro_rec']:.4f}",
        f"\n  {'Class':<12} {'Prec':>8} {'Rec':>8} {'F1':>8} {'Support':>9}",
        f"  {'-'*50}",
    ]
    for label in LABELS:
        pc = m["per_class"][label]
        lines.append(
            f"  {label:<12} {pc['precision']:>8.3f} {pc['recall']:>8.3f} "
            f"{pc['f1']:>8.3f} {pc['support']:>9,}"
        )
    text = "\n".join(lines)
    print(text)
    if file:
        file.write(text + "\n")


def main():
    print("[KURAL] Full evaluation pipeline\n")

    # 1. Load data
    df = load_dataset()

    # 2. Split (saves test.csv for future use)
    _, val_df, test_df = make_splits(df)

    val_texts  = val_df["text"].tolist()
    test_texts = test_df["text"].tolist()
    val_ids    = val_df["label"].map(LABEL2ID).to_numpy()
    test_ids   = test_df["label"].map(LABEL2ID).to_numpy()

    # 3. Get logits
    print("\n[KURAL] Running model on validation set...")
    val_logits  = get_logits(val_texts)
    print("[KURAL] Running model on test set...")
    test_logits = get_logits(test_texts)

    zero_bias = np.zeros(len(LABELS), dtype=np.float32)

    # 4. Baseline metrics
    baseline_val_preds  = np.argmax(val_logits,  axis=1)
    baseline_test_preds = np.argmax(test_logits, axis=1)
    m_val_base  = compute_metrics(val_ids,  baseline_val_preds)
    m_test_base = compute_metrics(test_ids, baseline_test_preds)

    # 5. Fit logit bias on val only
    print("\n[KURAL] Fitting logit bias on validation set...")
    bias = fit_logit_bias(val_logits, val_ids, objective="macro_f1")
    print(f"  Bias: {[round(float(b),3) for b in bias]}")

    calib_val_preds  = np.argmax(val_logits  + bias, axis=1)
    calib_test_preds = np.argmax(test_logits + bias, axis=1)
    m_val_calib  = compute_metrics(val_ids,  calib_val_preds)
    m_test_calib = compute_metrics(test_ids, calib_test_preds)

    # 6. Fit per-class thresholds on val only
    print("[KURAL] Fitting per-class thresholds on validation set...")
    val_probs  = softmax(val_logits  + bias)
    test_probs = softmax(test_logits + bias)
    thresholds = fit_thresholds(val_probs, val_ids)
    print(f"  Thresholds: {dict(zip(LABELS, [round(float(t),2) for t in thresholds]))}")

    thresh_val_preds  = apply_thresholds(val_probs,  thresholds)
    thresh_test_preds = apply_thresholds(test_probs, thresholds)
    m_val_thresh  = compute_metrics(val_ids,  thresh_val_preds)
    m_test_thresh = compute_metrics(test_ids, thresh_test_preds)

    # 7. Report
    report_path = OUT_DIR / "full_eval_report.txt"
    with open(report_path, "w", encoding="utf-8") as f:
        header = (
            "KURAL FULL EVALUATION REPORT\n"
            f"Dataset : {DATASET.name}  "
            f"(val={len(val_df):,}  test={len(test_df):,})\n"
            f"Model   : {MODEL_PATH.name}\n"
            f"MAX_LENGTH = {MAX_LENGTH}  (matches training)\n"
        )
        print(header); f.write(header + "\n")

        print_metrics("BASELINE — Validation",  m_val_base,   f)
        print_metrics("BASELINE — Test (held-out)", m_test_base, f)
        print_metrics("CALIBRATED — Validation", m_val_calib,  f)
        print_metrics("CALIBRATED — Test (held-out)", m_test_calib, f)
        print_metrics("CALIBRATED + THRESHOLDS — Validation", m_val_thresh, f)
        print_metrics("CALIBRATED + THRESHOLDS — Test (held-out)", m_test_thresh, f)

        summary = (
            f"\n{'='*60}\n"
            f"  SUMMARY\n"
            f"{'='*60}\n"
            f"  Baseline test accuracy    : {m_test_base['accuracy']:.2f}%  "
            f"Macro F1={m_test_base['macro_f1']:.4f}\n"
            f"  Calibrated test accuracy  : {m_test_calib['accuracy']:.2f}%  "
            f"Macro F1={m_test_calib['macro_f1']:.4f}\n"
            f"  +Thresholds test accuracy : {m_test_thresh['accuracy']:.2f}%  "
            f"Macro F1={m_test_thresh['macro_f1']:.4f}\n"
        )
        print(summary); f.write(summary)

        # Confusion pairs analysis
        f.write("\nTOP CONFUSION PAIRS (test, calibrated):\n")
        pair_counts: Counter = Counter()
        for t, p in zip(test_ids, calib_test_preds):
            if t != p:
                pair_counts[(LABELS[t], LABELS[p])] += 1
        for (true_l, pred_l), cnt in pair_counts.most_common(10):
            line = f"  {true_l:<12} -> {pred_l:<12}  {cnt:>5}"
            print(line); f.write(line + "\n")

    print(f"\n[KURAL] Report saved -> {report_path}")

    # 8. Save confusion matrices
    save_confusion_matrix(test_ids, baseline_test_preds,
                          "Baseline (test)", OUT_DIR / "confusion_matrix_baseline.png")
    save_confusion_matrix(test_ids, calib_test_preds,
                          "Calibrated (test)", OUT_DIR / "confusion_matrix_calibrated.png")

    # 9. Save calibration.json if calibration improved val F1
    if m_val_calib["macro_f1"] > m_val_base["macro_f1"]:
        cal_path = MODEL_PATH / "calibration.json"
        cal_data = {
            "labels":          LABELS,
            "bias":            bias.tolist(),
            "thresholds":      thresholds.tolist(),
            "objective":       "macro_f1",
            "validation_size": len(val_df),
            "val_baseline_f1":   m_val_base["macro_f1"],
            "val_calibrated_f1": m_val_calib["macro_f1"],
        }
        cal_path.write_text(json.dumps(cal_data, indent=2) + "\n", encoding="utf-8")
        print(f"[KURAL] Calibration saved -> {cal_path}")
    else:
        print("[KURAL] Calibration did not improve val F1 — not saving.")

    # 10. Bottleneck analysis
    print("\n[KURAL] BOTTLENECK ANALYSIS:")
    pc = m_test_calib["per_class"]
    weakest  = min(pc, key=lambda l: pc[l]["f1"])
    strongest = max(pc, key=lambda l: pc[l]["f1"])
    print(f"  Strongest class : {strongest} (F1={pc[strongest]['f1']:.3f})")
    print(f"  Weakest class   : {weakest}   (F1={pc[weakest]['f1']:.3f})")
    print(f"\n  If test accuracy < 75%: retraining is required.")
    print(f"  Key retraining levers (see PHASE 3 in audit):")
    print(f"    - More epochs (currently stopped at 3/10)")
    print(f"    - Larger dataset (currently 21k balanced; target 70k+)")
    print(f"    - Fix confusion class label noise (curiosity/surprise != confusion)")
    print(f"    - Lower learning rate warmup for better convergence")


if __name__ == "__main__":
    main()
