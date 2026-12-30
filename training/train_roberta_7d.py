"""
Train a 7D regression RoBERTa model to reproduce kural_roberta_7d.

Usage:
    cd backend
    pip install -r requirements.txt
    python ../training/train_roberta_7d.py --epochs 5 --batch-size 16 --output ../model/kural_roberta_7d/kural_roberta_7d
"""

import argparse
import ast
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "training"))

from label_mapping import multilabel_vector_to_7d, EMOTION_DIMS as ROBERTA_7D_DIMS  # noqa: E402

DATASET = ROOT / "datasets" / "kural_encoded_dataset.csv"
BASE_MODEL = "roberta-large"


def load_dataset(max_samples: int = 0):
    df = pd.read_csv(DATASET)
    if max_samples:
        df = df.sample(min(max_samples, len(df)), random_state=42)

    texts = df["text"].astype(str).tolist()
    labels = []
    for raw in df["label_vector"]:
        vec = np.array(ast.literal_eval(raw), dtype=np.float32)
        d = multilabel_vector_to_7d(vec.tolist())
        labels.append(np.array([d[k] for k in ROBERTA_7D_DIMS], dtype=np.float32))

    return texts, labels


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--max-samples", type=int, default=0)
    parser.add_argument("--output", type=str, default=str(ROOT / "model" / "kural_roberta_7d" / "kural_roberta_7d"))
    args = parser.parse_args()

    import torch
    from datasets import Dataset
    from transformers import (
        AutoTokenizer,
        AutoModelForSequenceClassification,
        TrainingArguments,
        Trainer,
    )

    print(f"[KURAL] Loading dataset from {DATASET}")
    texts, labels = load_dataset(args.max_samples)
    print(f"[KURAL] {len(texts)} samples loaded")

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

    def tokenize(batch):
        return tokenizer(batch["text"], truncation=True, max_length=128, padding="max_length")

    ds = Dataset.from_dict({"text": texts, "labels": labels})
    ds = ds.map(tokenize, batched=True, remove_columns=["text"])
    ds = ds.train_test_split(test_size=0.1, seed=42)

    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL,
        num_labels=7,
        problem_type="regression",
        id2label={i: ROBERTA_7D_DIMS[i] for i in range(7)},
        label2id={v: k for k, v in enumerate(ROBERTA_7D_DIMS)},
    )

    def compute_metrics(eval_pred):
        preds, label_ids = eval_pred
        rmse = float(np.sqrt(np.mean((preds - label_ids) ** 2)))
        return {"eval_rmse": rmse}

    training_args = TrainingArguments(
        output_dir=args.output,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        learning_rate=args.lr,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="eval_rmse",
        greater_is_better=False,
        save_total_limit=2,
        fp16=torch.cuda.is_available(),
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=ds["train"],
        eval_dataset=ds["test"],
        compute_metrics=compute_metrics,
    )

    print("[KURAL] Training...")
    trainer.train()
    trainer.save_model(args.output)
    tokenizer.save_pretrained(args.output)
    print(f"[KURAL] Model saved to {args.output}")


if __name__ == "__main__":
    main()
