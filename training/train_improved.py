"""
KURAL — Improved RoBERTa-large fine-tuning script.

Addresses the bottlenecks identified in the Phase 1 audit:
  1. Training stopped at 3/10 epochs — now runs to convergence
  2. Dataset too small (21k) — targets 70k+ with external data
  3. Confusion class label noise — curiosity/surprise removed from confusion
  4. Warmup too short — increased to 10%
  5. No label smoothing — added 0.1
  6. Reproducibility — fixed seeds everywhere

Run on Kaggle/Colab (GPU required for roberta-large):
    python training/train_improved.py --epochs 10 --batch-size 16

Run locally (CPU, small test):
    python training/train_improved.py --epochs 2 --batch-size 4 --max-samples 5000
"""
from __future__ import annotations

import argparse
import os
import random
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.utils import resample

CAPESTONE_DIR = Path(os.environ.get("CAPESTONE_DIR", Path(__file__).resolve().parent.parent))
MODEL_OUT     = Path(os.environ.get("MODEL_OUT", CAPESTONE_DIR / "model" / "kural-roberta-v2"))
DATASET       = CAPESTONE_DIR / "datasets" / "kural_clean_dataset.csv"
EXTRA_DIR     = CAPESTONE_DIR / "datasets" / "extra"
SPLITS_DIR    = CAPESTONE_DIR / "datasets" / "splits"

BASE_MODEL  = "roberta-large"
MAX_LENGTH  = 128   # matches original training; do NOT change without retraining from scratch
SEED        = 42

# ── Label mapping ─────────────────────────────────────────────────────────────
# Key fix: curiosity and surprise are NOT confusion.
# They are cognitively distinct and pollute the confusion class.
# Realization is borderline — kept in confusion as it implies cognitive uncertainty.
GE_TO_7 = {
    "admiration": "joy", "amusement": "joy", "excitement": "joy",
    "gratitude": "joy",  "love": "joy",      "pride": "joy",
    "joy": "joy",        "relief": "joy",    "caring": "joy",
    "optimism": "optimism", "approval": "optimism", "desire": "optimism",
    "anger": "anger",    "annoyance": "anger", "disgust": "anger",
    "disapproval": "anger",
    "fear": "anxiety",   "nervousness": "anxiety", "embarrassment": "anxiety",
    # curiosity and surprise removed from confusion — they are NOT confusion
    "confusion": "confusion", "realization": "confusion",
    "sadness": "sadness", "grief": "sadness", "remorse": "sadness",
    "disappointment": "sadness",
    "neutral": "neutral",
    # curiosity -> neutral (it's a neutral cognitive state, not confusion)
    "curiosity": "neutral",
    # surprise -> joy or neutral depending on valence; map to neutral as safe default
    "surprise": "neutral",
}

KURAL_LABELS = ["joy", "neutral", "anger", "optimism", "confusion", "sadness", "anxiety"]
LABEL2ID     = {l: i for i, l in enumerate(KURAL_LABELS)}
ID2LABEL     = {i: l for i, l in enumerate(KURAL_LABELS)}

# Target samples per class in balanced training set
# Larger than original 3000 to give the model more signal
TARGET_COUNT = 8000   # 7 x 8,000 = 56,000 balanced training samples


def set_seed(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


def load_raw(max_samples: int | None = None) -> pd.DataFrame:
    df = pd.read_csv(DATASET)[["text", "label"]].dropna()
    df["text"]  = df["text"].astype(str)
    df = df[df["label"].isin(KURAL_LABELS)].reset_index(drop=True)

    # Load extra data if available
    extra_frames = []
    if EXTRA_DIR.exists():
        for csv_path in sorted(EXTRA_DIR.glob("*.csv")):
            try:
                df_extra = pd.read_csv(csv_path)[["text", "label"]].dropna()
                df_extra = df_extra[df_extra["label"].isin(KURAL_LABELS)]
                df_extra["text"] = df_extra["text"].astype(str)
                extra_frames.append(df_extra)
            except Exception:
                pass

    if extra_frames:
        df = pd.concat([df] + extra_frames, ignore_index=True)

    df = df.drop_duplicates(subset=["text", "label"]).reset_index(drop=True)

    if max_samples:
        # Stratified subsample for quick local testing
        df, _ = train_test_split(
            df, train_size=min(max_samples, len(df)),
            stratify=df["label"], random_state=SEED
        )
        df = df.reset_index(drop=True)

    print(f"[data] Total unique rows: {len(df):,}")
    for l in KURAL_LABELS:
        print(f"  {l:<12} {(df['label']==l).sum():>8,}")
    return df


def stratified_split(df: pd.DataFrame):
    SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    train_val, test = train_test_split(
        df, test_size=0.10, stratify=df["label"], random_state=SEED
    )
    train, val = train_test_split(
        train_val, test_size=0.111, stratify=train_val["label"], random_state=SEED
    )
    train = train.reset_index(drop=True)
    val   = val.reset_index(drop=True)
    test  = test.reset_index(drop=True)

    # Save test and val — never modify these after saving
    test.to_csv(SPLITS_DIR / "test.csv", index=False)
    val.to_csv( SPLITS_DIR / "val.csv",  index=False)
    print(f"\n[split] Train={len(train):,}  Val={len(val):,}  Test={len(test):,}")
    print(f"  Test saved -> {SPLITS_DIR / 'test.csv'}")
    return train, val, test


def balance_train(df_train: pd.DataFrame, target: int) -> pd.DataFrame:
    balanced = []
    print(f"\n[balance] Target {target:,} per class:")
    for cls in KURAL_LABELS:
        subset = df_train[df_train["label"] == cls]
        n = len(subset)
        if n < target:
            subset = resample(subset, replace=True,  n_samples=target, random_state=SEED)
            print(f"  {cls:<12} {n:>8,} -> {target:,} (upsampled)")
        elif n > target:
            subset = resample(subset, replace=False, n_samples=target, random_state=SEED)
            print(f"  {cls:<12} {n:>8,} -> {target:,} (downsampled)")
        else:
            print(f"  {cls:<12} {n:>8,} (exact)")
        balanced.append(subset)
    df_bal = pd.concat(balanced).sample(frac=1, random_state=SEED).reset_index(drop=True)
    print(f"  Total: {len(df_bal):,}")
    return df_bal


def compute_class_weights(labels: list) -> "np.ndarray":
    counts = np.bincount([LABEL2ID[l] for l in labels], minlength=len(KURAL_LABELS)).astype(float)
    counts = np.where(counts == 0, 1.0, counts)
    return (counts.sum() / (len(KURAL_LABELS) * counts)).astype(np.float32)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs",       type=int,   default=10)
    parser.add_argument("--batch-size",   type=int,   default=16)
    parser.add_argument("--lr",           type=float, default=1e-5)
    parser.add_argument("--max-samples",  type=int,   default=None,
                        help="Subsample for quick local testing")
    parser.add_argument("--target-count", type=int,   default=TARGET_COUNT)
    parser.add_argument("--resume",       type=str,   default=None)
    args = parser.parse_args()

    set_seed(SEED)

    import torch
    from datasets import Dataset
    from transformers import (
        AutoModelForSequenceClassification, AutoTokenizer,
        TrainingArguments, Trainer, EarlyStoppingCallback,
        DataCollatorWithPadding,
    )

    # ── Data ──────────────────────────────────────────────────────────────────
    df_raw = load_raw(args.max_samples)
    df_train, df_val, df_test = stratified_split(df_raw)

    # Class weights computed BEFORE balancing (reflects real distribution)
    class_weights = compute_class_weights(df_train["label"].tolist())
    print(f"\n[weights] {dict(zip(KURAL_LABELS, class_weights.round(3).tolist()))}")

    df_train_bal = balance_train(df_train, args.target_count)

    # ── Tokenise ──────────────────────────────────────────────────────────────
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

    def tokenize(batch):
        return tokenizer(batch["text"], truncation=True,
                         max_length=MAX_LENGTH, padding=False)

    ds_train = Dataset.from_dict({
        "text":   df_train_bal["text"].tolist(),
        "labels": [LABEL2ID[l] for l in df_train_bal["label"]],
    }).map(tokenize, batched=True, remove_columns=["text"])

    ds_val = Dataset.from_dict({
        "text":   df_val["text"].tolist(),
        "labels": [LABEL2ID[l] for l in df_val["label"]],
    }).map(tokenize, batched=True, remove_columns=["text"])

    collator = DataCollatorWithPadding(tokenizer)

    print(f"\n[train] Train={len(ds_train):,}  Val={len(ds_val):,}")

    # ── Model ─────────────────────────────────────────────────────────────────
    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL,
        num_labels=len(KURAL_LABELS),
        id2label=ID2LABEL,
        label2id=LABEL2ID,
    )

    weights_tensor = torch.tensor(class_weights)

    # Label smoothing + class-weighted cross-entropy
    # Label smoothing (0.1) reduces overconfidence on noisy labels
    label_smoothing = 0.1

    class WeightedSmoothTrainer(Trainer):
        def compute_loss(self, model, inputs, return_outputs=False, **kwargs):
            labels = inputs.pop("labels")
            outputs = model(**inputs)
            logits  = outputs.logits
            n_cls   = logits.shape[-1]
            device  = logits.device

            # Smooth targets
            smooth_labels = torch.full_like(
                logits, label_smoothing / (n_cls - 1)
            )
            smooth_labels.scatter_(1, labels.unsqueeze(1),
                                   1.0 - label_smoothing)

            # Weighted log-softmax loss
            log_probs = torch.nn.functional.log_softmax(logits, dim=-1)
            w = weights_tensor.to(device)[labels]
            loss = -(smooth_labels * log_probs).sum(dim=-1)
            loss = (loss * w).mean()
            return (loss, outputs) if return_outputs else loss

    def compute_metrics(eval_pred):
        preds, label_ids = eval_pred
        pred_ids = np.argmax(preds, axis=-1)
        acc = float((pred_ids == label_ids).mean())
        f1s = []
        for c in range(len(KURAL_LABELS)):
            tp = int(((pred_ids == c) & (label_ids == c)).sum())
            fp = int(((pred_ids == c) & (label_ids != c)).sum())
            fn = int(((pred_ids != c) & (label_ids == c)).sum())
            p  = tp / (tp + fp) if (tp + fp) else 0.0
            r  = tp / (tp + fn) if (tp + fn) else 0.0
            f1s.append(2 * p * r / (p + r) if (p + r) else 0.0)
        return {"accuracy": acc, "macro_f1": float(np.mean(f1s))}

    # ── Training args ─────────────────────────────────────────────────────────
    # Key improvements over original:
    #   - warmup_ratio 0.10 (was 0.06) — better convergence for large model
    #   - weight_decay 0.01 — unchanged
    #   - gradient_accumulation_steps 4 — effective batch = batch_size * 4
    #   - eval_strategy "epoch" — evaluate every epoch
    #   - early_stopping_patience 4 (was 3) — give more room to improve
    #   - fp16 when GPU available
    training_args = TrainingArguments(
        output_dir=str(MODEL_OUT),
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size * 2,
        learning_rate=args.lr,
        warmup_ratio=0.10,
        weight_decay=0.01,
        gradient_accumulation_steps=4,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="macro_f1",
        greater_is_better=True,
        save_total_limit=2,
        fp16=torch.cuda.is_available(),
        dataloader_num_workers=0,
        report_to="none",
        seed=SEED,
    )

    trainer = WeightedSmoothTrainer(
        model=model,
        args=training_args,
        train_dataset=ds_train,
        eval_dataset=ds_val,
        data_collator=collator,
        compute_metrics=compute_metrics,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=4)],
    )

    print(f"\n[KURAL] Training {BASE_MODEL} for up to {args.epochs} epochs...")
    trainer.train(resume_from_checkpoint=args.resume)
    trainer.save_model(str(MODEL_OUT))
    tokenizer.save_pretrained(str(MODEL_OUT))
    print(f"\n[KURAL] Model saved -> {MODEL_OUT}")
    print("[KURAL] Next: run evaluation/run_full_eval.py to evaluate on held-out test set.")


if __name__ == "__main__":
    main()
