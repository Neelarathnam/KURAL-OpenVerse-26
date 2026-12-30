"""Local burnout-only trainer for Option B.

This script automatically:
1. Finds the local project folder.
2. Detects an existing dataset in the local datasets/ directory.
3. Builds a 3-class burnout label set: Low / Medium / High.
4. Trains a dedicated RoBERTa burnout classifier.
5. Saves the trained burnout model locally.

Usage:
    python training/burnout_option_b_local.py
"""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

import numpy as np

print("== Burnout Option B launcher ==")
print("Checking required Python packages...")

REQUIRED = [
    "numpy",
    "pandas",
    "scikit-learn",
    "torch",
    "transformers",
    "datasets",
]

for pkg in REQUIRED:
    try:
        __import__(pkg if pkg != "scikit-learn" else "sklearn")
        print(f"OK: {pkg}")
    except ImportError:
        print(f"Installing missing package: {pkg}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

print("Imports starting...")
import pandas as pd
from datasets import Dataset
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from transformers import AutoModelForSequenceClassification, AutoTokenizer, Trainer, TrainingArguments


def find_project_root() -> Path:
    candidates = [
        Path(__file__).resolve().parent.parent,
        Path("E:/CapeStone"),
        Path("e:/CapeStone"),
        Path.cwd(),
    ]
    for candidate in candidates:
        if candidate.exists() and (candidate / "datasets").exists() and (candidate / "training").exists():
            return candidate
    raise FileNotFoundError(
        "Project root not found. Expected a folder containing datasets/ and training/."
    )


def detect_dataset(data_dir: Path) -> Path:
    candidates = [
        data_dir / "burnout_labels.csv",
        data_dir / "dataset.csv",
        data_dir / "train.csv",
        data_dir / "validation.csv",
        data_dir / "test.csv",
        data_dir / "kural_merged_dataset.csv",
        data_dir / "kural_clean_dataset.csv",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(f"No dataset file found in {data_dir}")


def map_burnout(score):
    if pd.isna(score):
        return None
    score = float(score)
    if score < 0.35:
        return "Low"
    if score < 0.70:
        return "Medium"
    return "High"


def derive_burnout_from_vector(vector):
    try:
        vec = ast.literal_eval(vector)
    except Exception:
        return None
    if not isinstance(vec, (list, tuple)) or len(vec) != 28:
        return None

    ROOT = find_project_root()
    sys.path.insert(0, str(ROOT / "training"))
    from label_mapping import multilabel_vector_to_7d

    seven_d = multilabel_vector_to_7d(list(vec))
    s = float(seven_d["Stress"])
    a = float(seven_d["Anxiety"])
    dep = float(seven_d["Depressive Affect"])
    pos = float(seven_d["Positive Affect"])
    clar = float(seven_d["Cognitive Clarity"])
    soc = float(seven_d["Social Connectedness"])
    mot = float(seven_d["Motivation"])

    score = (
        (s * 0.35 + a * 0.30 + dep * 0.35) * 0.45
        + ((1 - pos) * 0.25 + (1 - mot) * 0.25 + (1 - soc) * 0.20 + (1 - clar) * 0.15) * 0.30
        + 0.05
    )
    score = float(np.clip(score, 0.0, 1.0))
    return map_burnout(score)


def build_burnout_dataset(df: pd.DataFrame, out_path: Path) -> pd.DataFrame:
    if "burnout_label" not in df.columns:
        if "burnout_score" in df.columns:
            df = df.copy()
            df["burnout_label"] = df["burnout_score"].apply(map_burnout)
        elif "label_vector" in df.columns:
            df = df.copy()
            df["burnout_label"] = df["label_vector"].apply(derive_burnout_from_vector)
        else:
            raise ValueError("Dataset must contain either 'burnout_label', 'burnout_score', or 'label_vector'.")

    df = df[["text", "burnout_label"]].dropna().reset_index(drop=True)
    df["text"] = df["text"].astype(str).fillna("")
    df["burnout_label"] = df["burnout_label"].astype(str).str.strip()
    df = df[df["burnout_label"].isin(["Low", "Medium", "High"])].reset_index(drop=True)
    df.to_csv(out_path, index=False)
    return df


def main() -> None:
    print("Finding project root...")
    ROOT = find_project_root()
    DATA_DIR = ROOT / "datasets"
    MODEL_DIR = ROOT / "model"
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    LOCAL_CHECKPOINT = MODEL_DIR / "kural-roberta"

    print("=" * 70)
    print("Burnout-only Option B trainer")
    print(f"Project root: {ROOT}")
    print(f"Datasets dir: {DATA_DIR}")
    print(f"Model dir: {MODEL_DIR}")
    print(f"Local checkpoint: {LOCAL_CHECKPOINT}")
    print("=" * 70)

    print("Looking for dataset in datasets/...")
    dataset_path = detect_dataset(DATA_DIR)
    print(f"Using dataset: {dataset_path}")

    df = pd.read_csv(dataset_path)
    print(f"Loaded {len(df)} rows with columns: {list(df.columns)}")

    burnout_csv = DATA_DIR / "burnout_labels.csv"
    print(f"Creating burnout labels file: {burnout_csv}")
    burnout_df = build_burnout_dataset(df, burnout_csv)
    print("Burnout labels distribution:")
    print(burnout_df["burnout_label"].value_counts().to_dict())

    label2id = {"Low": 0, "Medium": 1, "High": 2}
    id2label = {v: k for k, v in label2id.items()}
    burnout_df = burnout_df[["text", "burnout_label"]].copy()
    burnout_df["label"] = burnout_df["burnout_label"].map(label2id)

    train_df, temp_df = train_test_split(
        burnout_df,
        test_size=0.2,
        stratify=burnout_df["label"],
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

    def tokenize(batch):
        return tokenizer(
            batch["text"],
            padding="max_length",
            truncation=True,
            max_length=128,
        )

    train_ds = train_ds.map(tokenize, batched=True)
    val_ds = val_ds.map(tokenize, batched=True)
    test_ds = test_ds.map(tokenize, batched=True)

    train_ds.set_format("torch", columns=["input_ids", "attention_mask", "label"])
    val_ds.set_format("torch", columns=["input_ids", "attention_mask", "label"])
    test_ds.set_format("torch", columns=["input_ids", "attention_mask", "label"])

    base_model = str(LOCAL_CHECKPOINT) if LOCAL_CHECKPOINT.exists() else "roberta-base"
    print(f"Loading base model from: {base_model}")
    model = AutoModelForSequenceClassification.from_pretrained(
        base_model,
        num_labels=3,
        id2label=id2label,
        label2id=label2id,
        ignore_mismatched_sizes=True,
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

    args = TrainingArguments(
        output_dir=str(MODEL_DIR / "burnout_model_tmp"),
        num_train_epochs=3,
        per_device_train_batch_size=8,
        per_device_eval_batch_size=8,
        warmup_ratio=0.1,
        learning_rate=2e-5,
        weight_decay=0.01,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        logging_dir=str(MODEL_DIR / "burnout_logs"),
        load_best_model_at_end=True,
        metric_for_best_model="f1_weighted",
        save_total_limit=2,
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        compute_metrics=compute_metrics,
    )

    print("\nTraining burnout classifier...\n")
    trainer.train()

    print("\nTesting saved model...\n")
    metrics = trainer.evaluate(test_ds)
    print(metrics)

    save_dir = MODEL_DIR / "burnout_model"
    save_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(save_dir)
    tokenizer.save_pretrained(save_dir)

    print("\n" + "=" * 70)
    print("Option B burnout training complete.")
    print(f"Model saved at: {save_dir}")
    print("Use this model as the dedicated burnout classifier.")
    print("Keep the current emotion model and 7D output unchanged.")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("\n=== Burnout trainer failed ===")
        print(type(exc).__name__, str(exc))
        print("\nCheck the dataset path and file names in the datasets folder.")
        raise
