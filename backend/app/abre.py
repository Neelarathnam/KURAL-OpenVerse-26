"""
ABRE — Academic Burnout Risk Estimation.
Uses current 7D state + TEDA + ESI as evidence.
NOT a diagnosis. Risk estimation only.
"""
from __future__ import annotations
from typing import Dict, List, Optional


def estimate(
    vector: Dict[str, float],
    teda: Optional[dict] = None,
    esi: Optional[dict] = None,
) -> dict:
    score = 0.0
    factors: List[str] = []

    # Current state signals
    if vector["Stress"] > 0.65:
        score += 0.20
        factors.append(f"High stress ({vector['Stress']:.0%})")
    if vector["Anxiety"] > 0.60:
        score += 0.18
        factors.append(f"Elevated anxiety ({vector['Anxiety']:.0%})")
    if vector["Depressive Affect"] > 0.55:
        score += 0.18
        factors.append(f"Elevated depressive affect ({vector['Depressive Affect']:.0%})")
    if vector["Motivation"] < 0.35:
        score += 0.15
        factors.append(f"Low motivation ({vector['Motivation']:.0%})")
    if vector["Positive Affect"] < 0.35:
        score += 0.12
        factors.append(f"Low positive affect ({vector['Positive Affect']:.0%})")
    if vector["Cognitive Clarity"] < 0.35:
        score += 0.10
        factors.append(f"Reduced cognitive clarity ({vector['Cognitive Clarity']:.0%})")
    if vector["Social Connectedness"] < 0.35:
        score += 0.07
        factors.append(f"Low social connectedness ({vector['Social Connectedness']:.0%})")

    # TEDA signals
    if teda and teda.get("status") == "ok":
        slopes = teda.get("slopes", {})
        if slopes.get("Stress", 0) > 0.02:
            score += 0.08
            factors.append("Stress trending upward over time")
        if slopes.get("Anxiety", 0) > 0.02:
            score += 0.06
            factors.append("Anxiety trending upward over time")
        if slopes.get("Motivation", 0) < -0.02:
            score += 0.06
            factors.append("Motivation declining over time")
        if slopes.get("Positive Affect", 0) < -0.02:
            score += 0.05
            factors.append("Positive affect declining over time")

    # ESI signals
    if esi and esi.get("status") == "ok":
        if esi["score"] < 0.40:
            score += 0.08
            factors.append(f"Low emotional stability (ESI={esi['score']:.2f})")

    score = min(1.0, score)

    if score < 0.25:
        level, color = "LOW", "green"
    elif score < 0.50:
        level, color = "MODERATE", "yellow"
    elif score < 0.75:
        level, color = "HIGH", "orange"
    else:
        level, color = "VERY HIGH", "red"

    insufficient = (
        (teda is None or teda.get("status") == "insufficient") and
        (esi is None or esi.get("status") == "insufficient")
    )

    note = (
        "Based on current emotional state only — insufficient history for temporal analysis."
        if insufficient else
        "Based on current emotional state and temporal trends."
    )

    return {
        "score": round(score, 3),
        "level": level,
        "color": color,
        "factors": factors,
        "note": note,
        "disclaimer": (
            "This is a risk estimation system, not a diagnosis. "
            "Your current pattern indicates elevated academic burnout risk. "
            "Please speak with a counselor or advisor if you are concerned."
        ) if score >= 0.50 else (
            "This is a risk estimation system, not a diagnosis."
        ),
    }


def format_output(abre: dict) -> str:
    lines = [
        "ACADEMIC BURNOUT RISK\n",
        f"  Risk Score: {abre['score']:.2f}",
        f"  Risk Level: {abre['level']}\n",
        "  Contributing Factors:",
    ]
    for i, f in enumerate(abre["factors"], 1):
        lines.append(f"    {i}. {f}")
    if not abre["factors"]:
        lines.append("    No significant risk factors detected.")
    lines.append(f"\n  Note: {abre['note']}")
    lines.append(f"\n  {abre['disclaimer']}")
    return "\n".join(lines)
