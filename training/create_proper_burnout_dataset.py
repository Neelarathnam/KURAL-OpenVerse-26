"""Validate and prepare a proper burnout dataset.

Expected CSV columns:
    text,burnout_label

Allowed labels:
    Low, Medium, High

This script checks that the dataset is valid and balanced enough for a real
burnout classifier.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ALLOWED = {"Low", "Medium", "High"}


def validate_dataset(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {"text", "burnout_label"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    df = df[["text", "burnout_label"]].dropna().reset_index(drop=True)
    df["text"] = df["text"].astype(str).str.strip()
    df["burnout_label"] = df["burnout_label"].astype(str).str.strip()
    df = df[df["text"].str.len() > 0].reset_index(drop=True)

    invalid = set(df["burnout_label"].unique()) - ALLOWED
    if invalid:
        raise ValueError(f"Invalid burnout labels found: {sorted(invalid)}. Allowed labels are Low, Medium, High.")

    counts = df["burnout_label"].value_counts()
    print("Burnout label distribution:")
    print(counts.to_string())

    if df["burnout_label"].nunique() < 2:
        raise ValueError("Dataset must contain at least two burnout classes.")

    if counts.min() < 20:
        print("WARNING: one class has fewer than 20 examples. This may hurt model quality.")

    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a proper burnout dataset.")
    parser.add_argument("--input", type=Path, required=True, help="CSV containing text and burnout_label.")
    args = parser.parse_args()

    df = validate_dataset(args.input)
    print(f"\nValid dataset rows: {len(df)}")
    print("Dataset is ready for burnout training.")


if __name__ == "__main__":
    main()
