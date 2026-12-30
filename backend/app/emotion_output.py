"""
emotion_output.py — Human-readable 7D emotional state formatting.
Never shows raw tensors to the user.
"""
from __future__ import annotations
from typing import Dict, List

DIMS = [
    "Stress", "Anxiety", "Depressive Affect",
    "Positive Affect", "Cognitive Clarity",
    "Social Connectedness", "Motivation",
]

SCALE = [
    (0.80, "Very High"),
    (0.60, "High"),
    (0.40, "Moderate"),
    (0.20, "Low"),
    (0.00, "Very Low"),
]


def _level(val: float) -> str:
    for threshold, label in SCALE:
        if val >= threshold:
            return label
    return "Very Low"


def format_7d(vector: Dict[str, float]) -> str:
    lines = ["7D EMOTIONAL STATE\n"]
    for dim in DIMS:
        val = vector[dim]
        pct = round(val * 100)
        lvl = _level(val)
        lines.append(f"  {dim:<22} {pct:>3}%  —  {lvl}")
    return "\n".join(lines)


def dominant_state(vector: Dict[str, float]) -> dict:
    """Return dominant emotional state and key signals."""
    signals: List[str] = []

    # High negative signals
    for dim in ["Stress", "Anxiety", "Depressive Affect"]:
        if vector[dim] >= 0.60:
            signals.append(f"High {dim}")

    # Low protective signals
    for dim in ["Positive Affect", "Motivation", "Cognitive Clarity", "Social Connectedness"]:
        if vector[dim] <= 0.40:
            signals.append(f"Low {dim}")

    # Dominant label
    if vector["Depressive Affect"] >= 0.65:
        dominant = "Depressive Affect"
    elif vector["Anxiety"] >= 0.65:
        dominant = "High Anxiety"
    elif vector["Stress"] >= 0.65:
        dominant = "High Stress"
    elif vector["Positive Affect"] >= 0.65 and vector["Motivation"] >= 0.60:
        dominant = "Positive & Motivated"
    elif vector["Positive Affect"] >= 0.60:
        dominant = "Positive Affect"
    elif vector["Cognitive Clarity"] <= 0.35:
        dominant = "Low Cognitive Clarity"
    elif vector["Social Connectedness"] <= 0.35:
        dominant = "Social Withdrawal"
    else:
        dominant = "Neutral / Mixed"

    # Interpretation
    if "High Stress" in signals and "High Anxiety" in signals:
        interpretation = "You appear to be under significant pressure with heightened worry. This combination can affect sleep, focus, and decision-making."
    elif "High Depressive Affect" in signals:
        interpretation = "There are signs of emotional heaviness. This is worth paying attention to — speaking with someone you trust can help."
    elif "Positive & Motivated" in dominant:
        interpretation = "Your emotional state looks strong right now. Positive affect and motivation are both elevated — a good foundation."
    elif "Low Cognitive Clarity" in signals:
        interpretation = "Your ability to focus and process information appears reduced. This is often a sign of mental fatigue rather than a permanent state."
    elif "Low Motivation" in signals:
        interpretation = "Motivation is low, which often signals depleted emotional reserves rather than lack of effort."
    else:
        interpretation = "Your emotional state shows a mixed profile. Some dimensions need attention while others are stable."

    return {
        "dominant": dominant,
        "signals": signals,
        "interpretation": interpretation,
    }


def full_report(vector: Dict[str, float]) -> str:
    state = dominant_state(vector)
    lines = [
        format_7d(vector),
        f"\nDominant Emotional State:\n  {state['dominant']}",
        "\nKey Signals:",
    ]
    for s in state["signals"]:
        lines.append(f"  • {s}")
    if not state["signals"]:
        lines.append("  • No significant signals detected")
    lines.append(f"\nInterpretation:\n  {state['interpretation']}")
    return "\n".join(lines)
