"""
TEDA — Temporal Emotion Drift Analysis.
Requires at least 3 historical 7D vectors to produce meaningful output.
"""
from __future__ import annotations
from typing import Dict, List, Optional
import numpy as np

DIMS = [
    "Stress", "Anxiety", "Depressive Affect",
    "Positive Affect", "Cognitive Clarity",
    "Social Connectedness", "Motivation",
]
MIN_HISTORY = 3


def analyse(history: List[Dict[str, float]]) -> dict:
    """
    Analyse drift across historical 7D vectors.
    Each entry is a dict with all 7 dimension keys.
    Returns structured TEDA output.
    """
    if len(history) < MIN_HISTORY:
        return {"status": "insufficient", "message": "TEDA: Insufficient temporal history"}

    n = len(history)
    x = np.arange(n, dtype=float)
    slopes: Dict[str, float] = {}
    for dim in DIMS:
        y = np.array([h[dim] for h in history])
        slopes[dim] = float(np.polyfit(x, y, 1)[0])

    trends: Dict[str, str] = {}
    for dim, slope in slopes.items():
        if slope > 0.02:
            trends[dim] = "↑ Increasing"
        elif slope < -0.02:
            trends[dim] = "↓ Decreasing"
        else:
            trends[dim] = "→ Stable"

    # Overall narrative
    negative_increasing = [d for d in ["Stress", "Anxiety", "Depressive Affect"] if slopes[d] > 0.02]
    positive_decreasing = [d for d in ["Positive Affect", "Motivation", "Cognitive Clarity"] if slopes[d] < -0.02]

    if negative_increasing and positive_decreasing:
        overall = f"Deteriorating pattern: {', '.join(negative_increasing)} rising while {', '.join(positive_decreasing)} declining."
    elif negative_increasing:
        overall = f"Negative dimensions rising: {', '.join(negative_increasing)}. Monitor closely."
    elif positive_decreasing:
        overall = f"Protective dimensions declining: {', '.join(positive_decreasing)}. Early warning signal."
    else:
        overall = "Emotional state is relatively stable across recent interactions."

    return {
        "status": "ok",
        "n_interactions": n,
        "trends": trends,
        "slopes": {k: round(v, 4) for k, v in slopes.items()},
        "overall": overall,
    }


def format_output(teda: dict) -> str:
    if teda["status"] == "insufficient":
        return teda["message"]
    lines = ["TEMPORAL EMOTION DRIFT\n"]
    for dim in DIMS:
        lines.append(f"  {dim:<22} {teda['trends'][dim]}")
    lines.append(f"\nOverall Trend:\n  {teda['overall']}")
    return "\n".join(lines)
