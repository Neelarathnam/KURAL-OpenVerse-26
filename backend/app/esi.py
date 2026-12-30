"""
ESI — Emotional Stability Index.
Requires at least 3 historical 7D vectors.
"""
from __future__ import annotations
from typing import Dict, List
import numpy as np

DIMS = [
    "Stress", "Anxiety", "Depressive Affect",
    "Positive Affect", "Cognitive Clarity",
    "Social Connectedness", "Motivation",
]
MIN_HISTORY = 3


def compute(history: List[Dict[str, float]]) -> dict:
    if len(history) < MIN_HISTORY:
        return {"status": "insufficient", "message": "ESI: Insufficient temporal history"}

    # Variability: mean std across all dims (lower = more stable)
    stds = []
    for dim in DIMS:
        vals = np.array([h[dim] for h in history])
        stds.append(float(np.std(vals)))
    mean_std = float(np.mean(stds))

    # Sudden changes: max single-step delta across all dims
    max_delta = 0.0
    for i in range(1, len(history)):
        for dim in DIMS:
            delta = abs(history[i][dim] - history[i-1][dim])
            if delta > max_delta:
                max_delta = delta

    # ESI: high variability and sudden changes = low stability
    # Score in [0,1] where 1 = perfectly stable
    variability_penalty = min(1.0, mean_std * 4.0)
    spike_penalty = min(1.0, max_delta * 2.0)
    score = float(np.clip(1.0 - (variability_penalty * 0.6 + spike_penalty * 0.4), 0.0, 1.0))

    if score >= 0.75:
        level = "High Stability"
        explanation = "Emotional state has been consistent across recent interactions."
    elif score >= 0.50:
        level = "Moderate Stability"
        explanation = "Some variability detected. Monitor for sustained changes."
    elif score >= 0.25:
        level = "Low Stability"
        explanation = "Notable emotional fluctuations. Consider stress management strategies."
    else:
        level = "Very Low Stability"
        explanation = "High emotional volatility detected. Significant support may be needed."

    return {
        "status": "ok",
        "score": round(score, 3),
        "level": level,
        "explanation": explanation,
        "mean_variability": round(mean_std, 4),
        "max_spike": round(max_delta, 4),
    }


def format_output(esi: dict) -> str:
    if esi["status"] == "insufficient":
        return esi["message"]
    return (
        f"EMOTIONAL STABILITY INDEX\n\n"
        f"  Score: {esi['score']:.2f}\n"
        f"  Level: {esi['level']}\n\n"
        f"  {esi['explanation']}"
    )
