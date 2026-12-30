"""Train a dedicated burnout model in Google Colab.

This script is meant to run after you upload a proper dataset file such as:
    datasets/burnout_dataset.csv

The file must contain:
    text,burnout_label

with class labels in {Low, Medium, High}.

Usage in Colab:
    !pip install -q transformers datasets pandas scikit-learn torch
    from google.colab import files
    uploaded = files.upload()
    !ls
    !python burnout_option_b_colab.py --source burnout_dataset.csv --output_dir burnout_model
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from datasets import Dataset
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from transformers import AutoModelForSequenceClassification, AutoTokenizer, Trainer, TrainingArguments


LABEL2ID = {"Low": 0, "Medium": 1, "High": 2}
ID2LABEL = {v: k for k, v in LABEL2ID.items()}


def load_dataset(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {"text", "burnout_label"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    df = df[["text", "burnout_label"]].dropna().reset_index(drop=True)
    df["text"] = df["text"].astype(str).fillna("")
    df["burnout_label"] = df["burnout_label"].astype(str).str.strip()
    df = df[df["burnout_label"].isin(["Low", "Medium", "High"])].reset_index(drop=True)

    if df.empty:
        raise ValueError("No valid rows found after filtering the dataset.")

    counts = df["burnout_label"].value_counts()
    print("Class distribution:")
    print(counts.to_string())

    if min(counts.values) < 10:
        print("WARNING: one or more classes are underrepresented. Consider balancing or collecting more data.")

    return df


def tokenize(batch, tokenizer):
    return tokenizer(batch["text"], padding="max_length", truncation=True, max_length=128)


def main() -> None:
    parser = argparse.ArgumentParser(description="Train a dedicated burnout classifier on a proper burnout dataset.")
    parser.add_argument("--source", type=str, required=True, help="CSV containing text and burnout_label.")
    parser.add_argument("--output_dir", type=str, default="burnout_model", help="Where to save the trained model.")
    args = parser.parse_args()

    df = load_dataset(args.source)
    df["label"] = df["burnout_label"].map(LABEL2ID)

    train_df, temp_df = train_test_split(
        df,
        test_size=0.2,
        stratify=df["label"],
        random_state=42,
    )
    val_df, test_df = train_test_split(
        temp_df,
        test_size=0.5,
        stratify=temp_df["label"],
        random_state=42,
    )

    print(f"Train rows: {len(train_df)}")
    print(f"Validation rows: {len(val_df)}")
    print(f"Test rows: {len(test_df)}")

    train_ds = Dataset.from_pandas(train_df[["text", "label"]])
    val_ds = Dataset.from_pandas(val_df[["text", "label"]])
    test_ds = Dataset.from_pandas(test_df[["text", "label"]])

    tokenizer = AutoTokenizer.from_pretrained("roberta-base")
    train_ds = train_ds.map(lambda batch: tokenize(batch, tokenizer), batched=True)
    val_ds = val_ds.map(lambda batch: tokenize(batch, tokenizer), batched=True)
    test_ds = test_ds.map(lambda batch: tokenize(batch, tokenizer), batched=True)

    train_ds.set_format("torch", columns=["input_ids", "attention_mask", "label"])
    val_ds.set_format("torch", columns=["input_ids", "attention_mask", "label"])
    test_ds.set_format("torch", columns=["input_ids", "attention_mask", "label"])

    model = AutoModelForSequenceClassification.from_pretrained(
        "roberta-base",
        num_labels=3,
        id2label=ID2LABEL,
        label2id=LABEL2ID,
    )

    def compute_metrics(eval_pred):
        logits, labels = eval_pred
        preds = logits.argmax(axis=-1)
        return {
            "accuracy": accuracy_score(labels, preds),
            "f1_weighted": f1_score(labels, preds, average="weighted", zero_division=0),
            "precision_weighted": precision_score(labels, preds, average="weighted", zero_division=0),
            "recall_weighted": recall_score(labels, preds, average="weighted", zero_division=0),
        }

    training_args = TrainingArguments(
        output_dir=str(Path(args.output_dir) / "tmp_run"),
        num_train_epochs=4,
        per_device_train_batch_size=8,
        per_device_eval_batch_size=8,
        warmup_ratio=0.1,
        learning_rate=2e-5,
        weight_decay=0.01,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        logging_dir=str(Path(args.output_dir) / "logs"),
        load_best_model_at_end=True,
        metric_for_best_model="f1_weighted",
        save_total_limit=2,
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        compute_metrics=compute_metrics,
    )

    print("\nTraining dedicated burnout model...\n")
    trainer.train()

    print("\nEvaluating on test set...\n")
    metrics = trainer.evaluate(test_ds)
    print(metrics)

    save_dir = Path(args.output_dir)
    save_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(save_dir)
    tokenizer.save_pretrained(save_dir)

    print(f"\nModel saved to: {save_dir}")
    print("Use this as your dedicated burnout classifier.")


if __name__ == "__main__":
    main()
