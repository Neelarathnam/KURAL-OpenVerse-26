"""Create a proper burnout dataset from the existing emotion dataset.

This script converts the current KURAL emotion dataset into a dedicated
Low / Medium / High burnout classification dataset. It is meant to be the
safe "dataset step" before training a separate burnout model in Colab.

Usage:
    python training/build_burnout_dataset.py
    python training/build_burnout_dataset.py --source datasets/train.csv --output datasets/burnout_dataset.csv
"""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

import pandas as pd


def find_project_root() -> Path:
    candidates = [
        Path(__file__).resolve().parent.parent,
        Path.cwd(),
        Path("E:/CapeStone"),
        Path("e:/CapeStone"),
    ]
    for candidate in candidates:
        if candidate.exists() and (candidate / "datasets").exists() and (candidate / "training").exists():
            return candidate
    raise FileNotFoundError("Project root not found.")


def score_to_label(score: float) -> str:
    if score < 0.35:
        return "Low"
    if score < 0.70:
        return "Medium"
    return "High"


def derive_burnout_score_from_label_vector(label_vector_raw) -> float:
    try:
        vec = ast.literal_eval(str(label_vector_raw))
    except Exception:
        return 0.0

    if not isinstance(vec, (list, tuple)):
        return 0.0

    root = find_project_root()
    sys.path.insert(0, str(root / "training"))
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
    return max(0.0, min(1.0, float(score)))


def build_dataset(source_path: Path, output_path: Path) -> pd.DataFrame:
    df = pd.read_csv(source_path)
    required = {"text"}
    if not required.issubset(df.columns):
        raise ValueError(f"Source file {source_path} must contain a 'text' column.")

    if "burnout_label" in df.columns:
        out = df[["text", "burnout_label"]].copy()
    elif "label_vector" in df.columns:
        out = df[["text", "label_vector"]].copy()
        out["burnout_score"] = out["label_vector"].apply(derive_burnout_score_from_label_vector)
        out["burnout_label"] = out["burnout_score"].apply(score_to_label)
        out = out[["text", "burnout_label"]]
    else:
        raise ValueError("The source data must contain either 'burnout_label' or 'label_vector'.")

    out = out.dropna(subset=["text", "burnout_label"]).reset_index(drop=True)
    out["text"] = out["text"].astype(str).fillna("")
    out["burnout_label"] = out["burnout_label"].astype(str).str.strip()
    out = out[out["burnout_label"].isin(["Low", "Medium", "High"])].reset_index(drop=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output_path, index=False)
    return out


def choose_source(data_dir: Path) -> Path:
    candidates = [
        data_dir / "burnout_labels.csv",
        data_dir / "burnout_dataset.csv",
        data_dir / "train.csv",
        data_dir / "kural_encoded_dataset.csv",
        data_dir / "kural_merged_dataset.csv",
        data_dir / "kural_clean_dataset.csv",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(f"No usable dataset found under {data_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a proper burnout dataset from the emotion dataset.")
    parser.add_argument("--source", type=Path, default=None, help="Optional source CSV path.")
    parser.add_argument("--output", type=Path, default=None, help="Output CSV path.")
    args = parser.parse_args()

    root = find_project_root()
    data_dir = root / "datasets"
    source_path = args.source or choose_source(data_dir)
    output_path = args.output or data_dir / "burnout_dataset.csv"

    print(f"Project root: {root}")
    print(f"Using source: {source_path}")
    print(f"Writing output: {output_path}")

    df = build_dataset(source_path, output_path)
    print("\nBurnout label distribution:")
    print(df["burnout_label"].value_counts().to_string())
    print(f"\nRows saved: {len(df)}")
    print("Dataset is ready for dedicated burnout training.")


if __name__ == "__main__":
    main()
