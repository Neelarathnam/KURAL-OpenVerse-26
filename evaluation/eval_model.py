"""
Evaluate the kural-roberta 7-class emotion classifier on the HELD-OUT test set.

This script now loads datasets/splits/test.csv, which is written by
train_roberta_cls.py BEFORE any oversampling and never touched during training.
It previously re-sampled from the full raw CSV, which meant most evaluated rows
had almost certainly been seen (duplicated) during training. That made every
"book chapter" number reported here training-set memorization, not generalization.
Do not point --data at the raw kural_encoded_dataset.csv for reported results.

Produces publication-ready metrics:
  - Overall accuracy
  - Per-class precision, recall, F1, support
  - Macro F1, weighted F1
  - Confusion matrix (saved as PNG)

Usage:
    cd backend
    pip install -r requirements.txt
    python ../evaluation/eval_model.py
"""

import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "training"))

TEST_SPLIT = ROOT / "datasets" / "splits" / "test.csv"
RAW_DATASET = ROOT / "datasets" / "kural_encoded_dataset.csv"
MODEL_PATH = ROOT / "model" / "kural-roberta"

KURAL_LABELS = ["joy", "neutral", "anger", "optimism", "confusion", "sadness", "anxiety"]


def load_held_out_test(path: Path):
    if not path.exists():
        raise FileNotFoundError(
            f"\n  {path} not found.\n"
            f"  This file is created by train_roberta_cls.py at training time.\n"
            f"  Re-run training first (it now saves the held-out split to disk),\n"
            f"  or evaluation numbers here cannot be trusted as held-out results.\n"
        )
    df = pd.read_csv(path)
    return df["text"].astype(str).tolist(), df["label"].tolist()


def run_model(texts: list, batch_size: int = 32):
    import torch
    from transformers import AutoTokenizer, AutoModelForSequenceClassification

    tokenizer = AutoTokenizer.from_pretrained(str(MODEL_PATH))
    model = AutoModelForSequenceClassification.from_pretrained(str(MODEL_PATH))
    model.eval()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device)

    pred_labels = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i: i + batch_size]
        enc = tokenizer(batch, truncation=True, max_length=128, padding=True, return_tensors="pt")
        enc = {k: v.to(device) for k, v in enc.items()}
        with torch.no_grad():
            logits = model(**enc).logits.cpu().numpy()
        ids = np.argmax(logits, axis=-1)
        pred_labels.extend(model.config.id2label[int(j)] for j in ids)
        if (i // batch_size) % 10 == 0:
            print(f"  [{i}/{len(texts)}]", end="\r")

    print()
    return pred_labels


def print_report(true_labels, pred_labels):
    true_counts = Counter(true_labels)
    pred_counts = Counter(pred_labels)

    correct = sum(p == t for p, t in zip(pred_labels, true_labels))
    acc = correct / len(true_labels) * 100
    print(f"\n-- Overall Accuracy (held-out test set): {acc:.2f}% ({correct}/{len(true_labels)}) --\n")

    print(f"  {'Class':<12} {'Support':>8} {'Pred':>8} {'Precision':>10} {'Recall':>8} {'F1':>8}")
    print(f"  {'-'*58}")

    f1_list, weights = [], []
    for label in KURAL_LABELS:
        tp = sum(p == t == label for p, t in zip(pred_labels, true_labels))
        fp = pred_counts[label] - tp
        fn = true_counts[label] - tp
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        f1_list.append(f1)
        weights.append(true_counts[label])
        print(f"  {label:<12} {true_counts[label]:>8,} {pred_counts[label]:>8,} {prec:>10.3f} {rec:>8.3f} {f1:>8.3f}")

    print(f"  {'-'*58}")
    macro_f1 = float(np.mean(f1_list))
    weighted_f1 = float(np.average(f1_list, weights=weights))
    print(f"  {'Macro F1':<12} {'':>8} {'':>8} {'':>10} {'':>8} {macro_f1:>8.3f}")
    print(f"  {'Weighted F1':<12} {'':>8} {'':>8} {'':>10} {'':>8} {weighted_f1:>8.3f}")

    return acc, macro_f1, weighted_f1


def save_confusion_matrix(true_labels, pred_labels, output_path: Path):
    try:
        import matplotlib.pyplot as plt
        import matplotlib

        matplotlib.use("Agg")

        n = len(KURAL_LABELS)
        label2id = {l: i for i, l in enumerate(KURAL_LABELS)}
        cm = np.zeros((n, n), dtype=int)
        for t, p in zip(true_labels, pred_labels):
            if t in label2id and p in label2id:
                cm[label2id[t]][label2id[p]] += 1

        cm_norm = cm.astype(float) / (cm.sum(axis=1, keepdims=True) + 1e-9)

        fig, ax = plt.subplots(figsize=(8, 6))
        im = ax.imshow(cm_norm, cmap="Blues", vmin=0, vmax=1)
        plt.colorbar(im, ax=ax)

        ax.set_xticks(range(n))
        ax.set_yticks(range(n))
        ax.set_xticklabels(KURAL_LABELS, rotation=45, ha="right", fontsize=11)
        ax.set_yticklabels(KURAL_LABELS, fontsize=11)
        ax.set_xlabel("Predicted", fontsize=12)
        ax.set_ylabel("True", fontsize=12)
        ax.set_title("KURAL Emotion Classifier -- Confusion Matrix (held-out test)", fontsize=13, fontweight="bold")

        for i in range(n):
            for j in range(n):
                color = "white" if cm_norm[i, j] > 0.5 else "black"
                ax.text(j, i, f"{cm_norm[i,j]:.2f}\n({cm[i,j]})",
                        ha="center", va="center", fontsize=9, color=color)

        plt.tight_layout()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"\n  Confusion matrix saved -> {output_path}")
    except ImportError:
        print("\n  (matplotlib not available -- skipping confusion matrix)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=str, default=str(TEST_SPLIT),
                        help="Path to held-out test CSV. Defaults to datasets/splits/test.csv "
                             "written by training. Do not point this at the raw dataset for "
                             "reported results -- it was used (oversampled) for training.")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--save-cm", action="store_true", default=True)
    args = parser.parse_args()

    data_path = Path(args.data)
    if data_path.resolve() == RAW_DATASET.resolve():
        print("  WARNING: --data points at the raw training CSV. Rows here were used "
              "(and oversampled) during training. Results will not be a valid held-out "
              "evaluation. Use datasets/splits/test.csv instead.")

    print(f"Loading held-out test set from {data_path} ...")
    texts, true_labels = load_held_out_test(data_path)
    dist = Counter(true_labels)
    print("Class distribution in held-out test set (natural, unmodified):")
    for l in KURAL_LABELS:
        print(f"  {l:<12} {dist[l]:>5,}")

    print("\nRunning model inference...")
    pred_labels = run_model(texts, args.batch_size)

    acc, macro_f1, weighted_f1 = print_report(true_labels, pred_labels)

    if args.save_cm:
        cm_path = ROOT / "evaluation" / "results" / "confusion_matrix.png"
        save_confusion_matrix(true_labels, pred_labels, cm_path)

    print(f"\n-- Summary (for paper) --")
    print(f"  Held-out test, n={len(true_labels):,}, never seen during training or oversampling")
    print(f"  Accuracy={acc:.2f}%  Macro-F1={macro_f1:.3f}  Weighted-F1={weighted_f1:.3f}")


if __name__ == "__main__":
    main()
