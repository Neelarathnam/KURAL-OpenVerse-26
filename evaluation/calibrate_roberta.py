"""Calibrate a balanced-trained KURAL classifier without changing its weights.

The calibration bias is fitted on validation logits only, then checked on the
held-out test split. It is useful when training used class balancing because
the model's implicit class prior no longer matches production traffic.

Example:
    python evaluation/calibrate_roberta.py \
        --model /path/to/new/kural-roberta \
        --val datasets/splits/val.csv \
        --test datasets/splits/test.csv \
        --output /path/to/new/kural-roberta/calibration.json
"""

from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path

import numpy as np
import pandas as pd

LABELS = ["joy", "neutral", "anger", "optimism", "confusion", "sadness", "anxiety"]
GOEMOTIONS_LABELS = [
    "admiration", "amusement", "anger", "annoyance", "approval", "caring",
    "confusion", "curiosity", "desire", "disappointment", "disapproval",
    "disgust", "embarrassment", "excitement", "fear", "gratitude", "grief",
    "joy", "love", "nervousness", "optimism", "pride", "realization", "relief",
    "remorse", "sadness", "surprise", "neutral",
]
GOEMOTION_TO_LABEL = {
    "joy": "joy", "excitement": "joy", "amusement": "joy", "love": "joy",
    "gratitude": "joy", "pride": "joy", "relief": "joy", "admiration": "joy",
    "optimism": "optimism",
    "sadness": "sadness", "grief": "sadness", "remorse": "sadness",
    "disappointment": "sadness",
    "anger": "anger", "annoyance": "anger", "disgust": "anger",
    "fear": "anxiety", "nervousness": "anxiety",
    "confusion": "confusion",
    "neutral": "neutral", "approval": "neutral", "disapproval": "neutral",
    "caring": "neutral", "curiosity": "neutral", "desire": "neutral",
    "realization": "neutral", "surprise": "neutral", "embarrassment": "neutral",
}


def load_frame(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if "label" in frame.columns:
        return frame[["text", "label"]].dropna()
    if "label_vector" not in frame.columns:
        raise ValueError(f"{path} needs either label or label_vector")

    def vector_label(raw_vector: str) -> str:
        vector = ast.literal_eval(raw_vector)
        for index, value in enumerate(vector):
            if value == 1:
                return GOEMOTION_TO_LABEL.get(GOEMOTIONS_LABELS[index], "neutral")
        return "neutral"

    result = frame[["text", "label_vector"]].dropna().copy()
    result["label"] = result["label_vector"].map(vector_label)
    return result[["text", "label"]]


def metrics(logits: np.ndarray, labels: np.ndarray, bias: np.ndarray) -> dict:
    predictions = np.argmax(logits + bias, axis=1)
    f1_scores = []
    for class_id in range(len(LABELS)):
        true = labels == class_id
        pred = predictions == class_id
        tp = np.sum(true & pred)
        precision = tp / np.sum(pred) if np.sum(pred) else 0.0
        recall = tp / np.sum(true) if np.sum(true) else 0.0
        f1_scores.append(
            2 * precision * recall / (precision + recall)
            if precision + recall else 0.0
        )
    return {
        "accuracy": float(np.mean(predictions == labels)),
        "macro_f1": float(np.mean(f1_scores)),
        "per_class_f1": dict(zip(LABELS, map(float, f1_scores))),
    }


def load_logits(model_path: Path, frame: pd.DataFrame, batch_size: int) -> np.ndarray:
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(str(model_path))
    model = AutoModelForSequenceClassification.from_pretrained(str(model_path))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device).eval()
    chunks = []
    texts = frame["text"].astype(str).tolist()
    for start in range(0, len(texts), batch_size):
        encoded = tokenizer(
            texts[start:start + batch_size],
            truncation=True,
            max_length=128,  # must match training MAX_LENGTH
            padding=True,
            return_tensors="pt",
        )
        encoded = {key: value.to(device) for key, value in encoded.items()}
        with torch.no_grad():
            chunks.append(model(**encoded).logits.cpu().numpy())
    return np.concatenate(chunks)


def fit_bias(logits: np.ndarray, labels: np.ndarray, objective: str) -> np.ndarray:
    """Coordinate-search one additive logit bias per class on validation data."""
    bias = np.zeros(logits.shape[1], dtype=np.float32)

    def score(candidate: np.ndarray) -> float:
        result = metrics(logits, labels, candidate)
        return result[objective]

    best_score = score(bias)
    for step in (0.25, 0.05, 0.01):
        improved = True
        while improved:
            improved = False
            for class_id in range(logits.shape[1]):
                best_bias = bias[class_id]
                for delta in (-step, step):
                    candidate = bias.copy()
                    candidate[class_id] += delta
                    candidate_score = score(candidate)
                    if candidate_score > best_score + 1e-8:
                        best_score = candidate_score
                        best_bias = candidate[class_id]
                        improved = True
                bias[class_id] = best_bias
    return bias


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--val", required=True, type=Path)
    parser.add_argument("--test", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--objective", choices=("accuracy", "macro_f1"), default="macro_f1")
    args = parser.parse_args()

    val = load_frame(args.val)
    test = load_frame(args.test)
    label_to_id = {label: index for index, label in enumerate(LABELS)}
    val_labels = val["label"].map(label_to_id).to_numpy()
    test_labels = test["label"].map(label_to_id).to_numpy()
    if np.any(pd.isna(val_labels)) or np.any(pd.isna(test_labels)):
        raise ValueError("Validation/test data contains a label outside the seven KURAL classes")

    print("Loading validation logits...")
    val_logits = load_logits(args.model, val, args.batch_size)
    print("Loading held-out test logits...")
    test_logits = load_logits(args.model, test, args.batch_size)
    zero_bias = np.zeros(len(LABELS), dtype=np.float32)
    bias = fit_bias(val_logits, val_labels.astype(int), args.objective)

    print("Validation:")
    print(json.dumps({"raw": metrics(val_logits, val_labels, zero_bias),
                      "calibrated": metrics(val_logits, val_labels, bias)}, indent=2))
    print("Held-out test:")
    print(json.dumps({"raw": metrics(test_logits, test_labels, zero_bias),
                      "calibrated": metrics(test_logits, test_labels, bias)}, indent=2))

    output = args.output or args.model / "calibration.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({
        "labels": LABELS,
        "bias": bias.tolist(),
        "objective": args.objective,
        "validation_size": len(val),
    }, indent=2) + "\n", encoding="utf-8")
    print(f"Calibration saved -> {output}")


if __name__ == "__main__":
    main()