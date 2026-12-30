"""
KURAL — Phase 2/3 Training Script
Targets 80%+ accuracy on 7-class emotion classification.

Key fixes over previous version:
  1. MAX_LENGTH=128 everywhere (training AND inference match)
  2. TARGET_COUNT=10000 (70K balanced train)
  3. warmup_ratio=0.10
  4. weight_decay=0.05
  5. label_smoothing=0.1
  6. gradient_accumulation=4 (effective batch=32)
  7. DeBERTa-v3-large option (--model deberta) for higher ceiling
  8. Saves val.csv and test.csv for calibration

Run on Kaggle:
  !python train_best.py --epochs 10 --batch-size 8 --model roberta
  !python train_best.py --epochs 10 --batch-size 4 --model deberta
"""

import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.utils import resample

CAPESTONE_DIR = Path(os.environ.get("CAPESTONE_DIR", "/kaggle/input/kural-dataset"))
MODEL_OUT     = Path("/kaggle/working/kural-roberta")
DATASET       = CAPESTONE_DIR / "datasets" / "kural_merged_dataset.csv"
SPLITS_DIR    = Path("/kaggle/working/splits")

KURAL_LABELS = ["joy", "neutral", "anger", "optimism", "confusion", "sadness", "anxiety"]
LABEL2ID     = {l: i for i, l in enumerate(KURAL_LABELS)}
ID2LABEL     = {i: l for i, l in enumerate(KURAL_LABELS)}

# ── Config ────────────────────────────────────────────────────────────────────
MAX_LENGTH    = 128   # MUST match inference — GoEmotions median ~60 tokens
TARGET_COUNT  = 10000 # 7 × 10K = 70K balanced train
TEST_SIZE     = 0.10
VAL_SIZE      = 0.10

MODEL_CONFIGS = {
    "roberta": {
        "base": "roberta-large",
        "lr": 2e-5,
        "warmup_ratio": 0.10,
        "weight_decay": 0.05,
        "label_smoothing": 0.1,
        "grad_accum": 4,
    },
    "deberta": {
        "base": "microsoft/deberta-v3-large",
        "lr": 1e-5,
        "warmup_ratio": 0.10,
        "weight_decay": 0.05,
        "label_smoothing": 0.1,
        "grad_accum": 8,
    },
}


def clean_text(text: str) -> str:
    """Normalize text — preserve emotional cues, fix artifacts."""
    import re, unicodedata
    text = str(text).strip()
    # Unicode normalize
    text = unicodedata.normalize("NFKC", text)
    # Collapse whitespace
    text = re.sub(r"\s+", " ", text)
    # Remove URLs
    text = re.sub(r"http\S+|www\.\S+", "", text)
    # Replace GoEmotions anonymization artifacts with natural words
    text = re.sub(r"\[NAME\]", "someone", text, flags=re.IGNORECASE)
    text = re.sub(r"\[RELIGION\]", "their religion", text, flags=re.IGNORECASE)
    # Remove reddit-style formatting
    text = re.sub(r"\*{1,2}(.+?)\*{1,2}", r"\1", text)
    text = re.sub(r"_{1,2}(.+?)_{1,2}", r"\1", text)
    # Preserve emoticons — do NOT strip them
    return text.strip()


def load_and_split():
    df = pd.read_csv(DATASET)[["text", "label"]].dropna()
    df["text"] = df["text"].apply(clean_text)
    df = df[df["label"].isin(KURAL_LABELS)]
    df = df[df["text"].str.len() >= 5]
    df = df.drop_duplicates("text").reset_index(drop=True)

    print(f"Loaded {len(df):,} rows after cleaning")
    print("Class distribution:")
    for cls in KURAL_LABELS:
        print(f"  {cls:<12} {(df['label']==cls).sum():>8,}")

    train_val, test = train_test_split(
        df, test_size=TEST_SIZE, stratify=df["label"], random_state=42
    )
    train, val = train_test_split(
        train_val, test_size=VAL_SIZE, stratify=train_val["label"], random_state=42
    )

    SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    test.to_csv(SPLITS_DIR / "test.csv", index=False)
    val.to_csv(SPLITS_DIR / "val.csv", index=False)
    print(f"\nSplit → Train:{len(train):,}  Val:{len(val):,}  Test:{len(test):,}")
    print(f"test.csv and val.csv saved to {SPLITS_DIR} — DO NOT use for training")
    return train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)


def balance_train(df_train: pd.DataFrame) -> pd.DataFrame:
    balanced = []
    print(f"\nBalancing train to {TARGET_COUNT:,} per class:")
    for cls in KURAL_LABELS:
        subset = df_train[df_train["label"] == cls]
        n = len(subset)
        if n < TARGET_COUNT:
            subset = resample(subset, replace=True, n_samples=TARGET_COUNT, random_state=42)
            print(f"  {cls:<12} {n:>8,} → {TARGET_COUNT:,} (upsampled)")
        elif n > TARGET_COUNT:
            subset = resample(subset, replace=False, n_samples=TARGET_COUNT, random_state=42)
            print(f"  {cls:<12} {n:>8,} → {TARGET_COUNT:,} (downsampled)")
        else:
            print(f"  {cls:<12} {n:>8,} (exact)")
        balanced.append(subset)
    return pd.concat(balanced).sample(frac=1, random_state=42).reset_index(drop=True)


def compute_metrics(eval_pred):
    preds, labels = eval_pred
    pred_ids = np.argmax(preds, axis=-1)
    acc = float((pred_ids == labels).mean())
    f1s = []
    for c in range(len(KURAL_LABELS)):
        tp = int(((pred_ids == c) & (labels == c)).sum())
        fp = int(((pred_ids == c) & (labels != c)).sum())
        fn = int(((pred_ids != c) & (labels == c)).sum())
        p = tp / (tp + fp) if (tp + fp) else 0.0
        r = tp / (tp + fn) if (tp + fn) else 0.0
        f1s.append(2 * p * r / (p + r) if (p + r) else 0.0)
    return {"accuracy": acc, "macro_f1": float(np.mean(f1s))}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs",     type=int,   default=10)
    parser.add_argument("--batch-size", type=int,   default=8)
    parser.add_argument("--model",      type=str,   default="roberta",
                        choices=["roberta", "deberta"])
    parser.add_argument("--resume",     type=str,   default=None)
    args = parser.parse_args()

    import torch
    from datasets import Dataset
    from transformers import (
        AutoTokenizer, AutoModelForSequenceClassification,
        TrainingArguments, Trainer, EarlyStoppingCallback,
        DataCollatorWithPadding,
    )

    cfg = MODEL_CONFIGS[args.model]
    print(f"\n[KURAL] Model: {cfg['base']}")
    print(f"[KURAL] Config: lr={cfg['lr']}  warmup={cfg['warmup_ratio']}  "
          f"wd={cfg['weight_decay']}  label_smooth={cfg['label_smoothing']}")

    # ── Data ──────────────────────────────────────────────────────────────────
    df_train, df_val, df_test = load_and_split()
    df_train_bal = balance_train(df_train)

    # ── Tokenize ──────────────────────────────────────────────────────────────
    tokenizer = AutoTokenizer.from_pretrained(cfg["base"])

    def tokenize(batch):
        return tokenizer(
            batch["text"], truncation=True,
            max_length=MAX_LENGTH, padding=False  # dynamic padding via collator
        )

    ds_train = Dataset.from_dict({
        "text":   df_train_bal["text"].tolist(),
        "labels": [LABEL2ID[l] for l in df_train_bal["label"]],
    }).map(tokenize, batched=True, remove_columns=["text"])

    ds_val = Dataset.from_dict({
        "text":   df_val["text"].tolist(),
        "labels": [LABEL2ID[l] for l in df_val["label"]],
    }).map(tokenize, batched=True, remove_columns=["text"])

    collator = DataCollatorWithPadding(tokenizer)
    print(f"\nTrain: {len(ds_train):,}  Val: {len(ds_val):,}")

    # ── Model ─────────────────────────────────────────────────────────────────
    model = AutoModelForSequenceClassification.from_pretrained(
        cfg["base"],
        num_labels=len(KURAL_LABELS),
        id2label=ID2LABEL,
        label2id=LABEL2ID,
        ignore_mismatched_sizes=True,
    )

    # ── Weighted loss + label smoothing ───────────────────────────────────────
    # Class weights from UNBALANCED train (before resampling) — reflects real distribution
    raw_counts = np.array([
        (df_train["label"] == cls).sum() for cls in KURAL_LABELS
    ], dtype=float)
    raw_counts = np.where(raw_counts == 0, 1.0, raw_counts)
    class_weights = torch.tensor(
        (raw_counts.sum() / (len(KURAL_LABELS) * raw_counts)).astype(np.float32)
    )

    label_smoothing = cfg["label_smoothing"]

    class WeightedSmoothTrainer(Trainer):
        def compute_loss(self, model, inputs, return_outputs=False, **kwargs):
            labels = inputs.pop("labels")
            outputs = model(**inputs)
            logits = outputs.logits
            n = logits.size(-1)
            # Label smoothing cross-entropy with class weights
            log_probs = torch.nn.functional.log_softmax(logits, dim=-1)
            smooth_labels = torch.full_like(log_probs, label_smoothing / (n - 1))
            smooth_labels.scatter_(1, labels.unsqueeze(1), 1.0 - label_smoothing)
            w = class_weights.to(logits.device)[labels]
            loss = -(smooth_labels * log_probs).sum(dim=-1)
            loss = (loss * w).mean()
            return (loss, outputs) if return_outputs else loss

    # ── Training args ─────────────────────────────────────────────────────────
    training_args = TrainingArguments(
        output_dir=str(MODEL_OUT),
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size * 2,
        learning_rate=cfg["lr"],
        warmup_ratio=cfg["warmup_ratio"],
        weight_decay=cfg["weight_decay"],
        gradient_accumulation_steps=cfg["grad_accum"],
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="macro_f1",
        greater_is_better=True,
        save_total_limit=2,
        fp16=torch.cuda.is_available() and args.model == "roberta",
        bf16=torch.cuda.is_available() and args.model == "deberta",
        report_to="none",
        dataloader_num_workers=2,
        seed=42,
    )

    trainer = WeightedSmoothTrainer(
        model=model,
        args=training_args,
        train_dataset=ds_train,
        eval_dataset=ds_val,
        compute_metrics=compute_metrics,
        data_collator=collator,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=3)],
    )

    print("\n[KURAL] Training...")
    trainer.train(resume_from_checkpoint=args.resume)
    trainer.save_model(str(MODEL_OUT))
    tokenizer.save_pretrained(str(MODEL_OUT))
    print(f"\n[KURAL] Model saved → {MODEL_OUT}")
    print(f"[KURAL] Next: run calibrate_roberta.py with val.csv and test.csv")


if __name__ == "__main__":
    main()
