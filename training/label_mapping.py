"""
Label mapping utilities for KURAL emotion classification.

Maps GoEmotions (28-class) labels to the 7-dimensional academic burnout
state space used by the KURAL pipeline and frontend dashboard.

Dimensions:
  0 — Stress
  1 — Anxiety
  2 — Depressive Affect
  3 — Positive Affect
  4 — Cognitive Clarity
  5 — Social Connectedness
  6 — Motivation
"""

from __future__ import annotations

from typing import Dict, List, Tuple

import numpy as np

# GoEmotions label order (must match datasets/train.csv label_vector columns)
GOEMOTIONS_LABELS: List[str] = [
    "admiration", "amusement", "anger", "annoyance", "approval", "caring",
    "confusion", "curiosity", "desire", "disappointment", "disapproval",
    "disgust", "embarrassment", "excitement", "fear", "gratitude", "grief",
    "joy", "love", "nervousness", "optimism", "pride", "realization", "relief",
    "remorse", "sadness", "surprise", "neutral",
]

EMOTION_DIMS: List[str] = [
    "Stress",
    "Anxiety",
    "Depressive Affect",
    "Positive Affect",
    "Cognitive Clarity",
    "Social Connectedness",
    "Motivation",
]

# Each GoEmotion → 7D weight vector (expert-derived for academic burnout context)
EMOTION_TO_7D: Dict[str, List[float]] = {
    "admiration":     [0.05, 0.05, 0.00, 0.70, 0.50, 0.40, 0.60],
    "amusement":      [0.05, 0.05, 0.00, 0.80, 0.50, 0.50, 0.60],
    "anger":          [0.80, 0.50, 0.30, 0.10, 0.30, 0.20, 0.30],
    "annoyance":      [0.60, 0.40, 0.20, 0.15, 0.35, 0.25, 0.30],
    "approval":       [0.05, 0.05, 0.00, 0.60, 0.55, 0.45, 0.55],
    "caring":         [0.05, 0.10, 0.05, 0.65, 0.50, 0.70, 0.55],
    "confusion":      [0.40, 0.45, 0.25, 0.20, 0.15, 0.30, 0.25],
    "curiosity":      [0.10, 0.15, 0.05, 0.55, 0.60, 0.40, 0.65],
    "desire":         [0.15, 0.20, 0.10, 0.60, 0.45, 0.35, 0.70],
    "disappointment": [0.50, 0.40, 0.55, 0.15, 0.30, 0.25, 0.20],
    "disapproval":    [0.45, 0.35, 0.30, 0.15, 0.35, 0.25, 0.25],
    "disgust":        [0.50, 0.40, 0.45, 0.10, 0.30, 0.20, 0.20],
    "embarrassment":  [0.45, 0.55, 0.40, 0.15, 0.25, 0.20, 0.20],
    "excitement":     [0.10, 0.15, 0.00, 0.75, 0.55, 0.50, 0.75],
    "fear":           [0.60, 0.85, 0.35, 0.10, 0.25, 0.20, 0.20],
    "gratitude":      [0.05, 0.05, 0.00, 0.75, 0.55, 0.60, 0.60],
    "grief":          [0.40, 0.50, 0.85, 0.05, 0.20, 0.15, 0.10],
    "joy":            [0.05, 0.05, 0.00, 0.90, 0.60, 0.65, 0.75],
    "love":           [0.05, 0.10, 0.05, 0.85, 0.50, 0.75, 0.65],
    "nervousness":    [0.55, 0.80, 0.35, 0.15, 0.30, 0.25, 0.30],
    "optimism":       [0.05, 0.10, 0.00, 0.70, 0.60, 0.50, 0.75],
    "pride":          [0.05, 0.05, 0.00, 0.75, 0.55, 0.45, 0.70],
    "realization":    [0.20, 0.25, 0.15, 0.45, 0.65, 0.35, 0.50],
    "relief":         [0.10, 0.15, 0.10, 0.65, 0.55, 0.45, 0.55],
    "remorse":        [0.45, 0.50, 0.60, 0.15, 0.30, 0.25, 0.20],
    "sadness":        [0.40, 0.45, 0.75, 0.10, 0.25, 0.20, 0.15],
    "surprise":       [0.20, 0.30, 0.10, 0.50, 0.45, 0.35, 0.45],
    "neutral":        [0.25, 0.25, 0.20, 0.45, 0.50, 0.40, 0.45],
}

# Build numpy mapping matrix: (28 emotions × 7 dimensions)
MAPPING_MATRIX = np.array(
    [EMOTION_TO_7D[label] for label in GOEMOTIONS_LABELS],
    dtype=np.float32,
)


def labels_to_7d(probabilities: Dict[str, float]) -> Dict[str, float]:
    """
    Project an emotion probability distribution onto the 7D burnout state space.

    Args:
        probabilities: Mapping of emotion label → probability (need not sum to 1).

    Returns:
        Dict with keys from EMOTION_DIMS, values in [0, 1].
    """
    vector = np.zeros(7, dtype=np.float32)
    total = 0.0

    for label, prob in probabilities.items():
        if label in EMOTION_TO_7D:
            vector += prob * np.array(EMOTION_TO_7D[label], dtype=np.float32)
            total += prob

    if total > 0:
        vector /= total

    vector = np.clip(vector, 0.0, 1.0)
    return {dim: round(float(vector[i]), 4) for i, dim in enumerate(EMOTION_DIMS)}


def multilabel_vector_to_7d(label_vector: List[int]) -> Dict[str, float]:
    """
    Convert a 28-d binary GoEmotions label vector to 7D state.

    Used when training data provides label_vector columns directly.
    """
    if len(label_vector) != len(GOEMOTIONS_LABELS):
        raise ValueError(
            f"Expected {len(GOEMOTIONS_LABELS)} labels, got {len(label_vector)}"
        )
    probs = {}
    active = [i for i, v in enumerate(label_vector) if v == 1]
    if not active:
        probs["neutral"] = 1.0
    else:
        weight = 1.0 / len(active)
        for idx in active:
            probs[GOEMOTIONS_LABELS[idx]] = weight
    return labels_to_7d(probs)


def dominant_emotion(label_vector: List[int]) -> Tuple[str, int]:
    """Return the first active emotion label from a multi-hot vector."""
    for i, v in enumerate(label_vector):
        if v == 1:
            return GOEMOTIONS_LABELS[i], i
    return "neutral", GOEMOTIONS_LABELS.index("neutral")


def get_label2id() -> Dict[str, int]:
    return {label: i for i, label in enumerate(GOEMOTIONS_LABELS)}


def get_id2label() -> Dict[int, str]:
    return {i: label for i, label in enumerate(GOEMOTIONS_LABELS)}
