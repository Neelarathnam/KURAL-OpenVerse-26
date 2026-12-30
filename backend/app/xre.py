"""
XRE — Explainable Recommendation Engine.
Every recommendation includes WHY it was generated.
"""
from __future__ import annotations
from typing import Dict, List, Optional

CATALOG = [
    {
        "id": "r1", "title": "Guided Breathing Reset",
        "description": "5-minute box breathing to lower acute stress before study sessions.",
        "next_step": "Inhale 4s, hold 4s, exhale 4s, hold 4s. Repeat 5 times.",
        "targets": {"Stress": "high", "Anxiety": "high"},
    },
    {
        "id": "r2", "title": "Mindfulness Body Scan",
        "description": "10-minute body-scan meditation to calm anxiety and restore awareness.",
        "next_step": "Find a quiet space, close your eyes, and slowly scan from head to toe.",
        "targets": {"Anxiety": "high", "Stress": "high"},
    },
    {
        "id": "r3", "title": "Pomodoro Focus Block",
        "description": "25/5 focused study cycles to rebuild cognitive clarity.",
        "next_step": "Set a 25-minute timer, work on one task only, then take a 5-minute break.",
        "targets": {"Cognitive Clarity": "low", "Motivation": "low"},
    },
    {
        "id": "r4", "title": "Break Tasks into Micro-Goals",
        "description": "Divide large assignments into small achievable steps.",
        "next_step": "Write down one task. Break it into 3 steps. Complete just the first step today.",
        "targets": {"Motivation": "low", "Stress": "high"},
    },
    {
        "id": "r5", "title": "Sleep Hygiene Routine",
        "description": "Consistent sleep window and screen-free wind-down routine.",
        "next_step": "Set a fixed bedtime. Avoid screens 30 minutes before sleep.",
        "targets": {"Depressive Affect": "high", "Positive Affect": "low"},
    },
    {
        "id": "r6", "title": "Peer Check-in",
        "description": "Schedule a meaningful conversation with a friend or mentor.",
        "next_step": "Message one person today — even a short check-in counts.",
        "targets": {"Social Connectedness": "low", "Depressive Affect": "high"},
    },
    {
        "id": "r7", "title": "Gratitude Journal",
        "description": "Write three wins from this week and one intention for tomorrow.",
        "next_step": "Open a notebook or notes app. Write 3 things that went okay today.",
        "targets": {"Positive Affect": "low", "Motivation": "low"},
    },
    {
        "id": "r8", "title": "Physical Movement Break",
        "description": "10-minute walk or light stretching to reset mental state.",
        "next_step": "Stand up now and walk for 10 minutes — outside if possible.",
        "targets": {"Stress": "high", "Cognitive Clarity": "low"},
    },
]


def _is_triggered(vector: Dict[str, float], targets: Dict[str, str]) -> tuple:
    signals = []
    for dim, condition in targets.items():
        val = vector.get(dim, 0.5)
        if condition == "high" and val > 0.60:
            signals.append(f"{dim}: {val:.0%} — High")
        elif condition == "low" and val < 0.40:
            signals.append(f"{dim}: {val:.0%} — Low")
    return len(signals) > 0, signals


def recommend(
    vector: Dict[str, float],
    teda: Optional[dict] = None,
    abre: Optional[dict] = None,
    top_k: int = 3,
) -> List[dict]:
    scored = []
    for item in CATALOG:
        triggered, signals = _is_triggered(vector, item["targets"])
        if not triggered:
            continue
        # Score = number of triggered signals
        score = len(signals)
        # Boost if ABRE is high
        if abre and abre.get("level") in ("HIGH", "VERY HIGH"):
            score += 1
        scored.append((score, item, signals))

    scored.sort(key=lambda x: -x[0])
    results = []
    for score, item, signals in scored[:top_k]:
        # Build WHY explanation
        why_parts = []
        for dim, condition in item["targets"].items():
            val = vector.get(dim, 0.5)
            if condition == "high" and val > 0.60:
                why_parts.append(f"{dim} is high ({val:.0%})")
            elif condition == "low" and val < 0.40:
                why_parts.append(f"{dim} is low ({val:.0%})")
        why = " and ".join(why_parts) + "." if why_parts else "Based on your current emotional profile."

        results.append({
            "id": item["id"],
            "title": item["title"],
            "description": item["description"],
            "why": why,
            "signals": signals,
            "next_step": item["next_step"],
        })

    # Fallback if nothing triggered
    if not results:
        results.append({
            "id": "r0",
            "title": "Regular Check-in",
            "description": "Your emotional state looks balanced. Keep maintaining healthy habits.",
            "why": "No significant risk signals detected in your current profile.",
            "signals": [],
            "next_step": "Continue your current routine and check in again tomorrow.",
        })

    return results


def format_output(recommendations: List[dict]) -> str:
    lines = ["RECOMMENDATIONS\n"]
    for i, r in enumerate(recommendations, 1):
        lines.append(f"  {i}. {r['title']}")
        lines.append(f"     {r['description']}")
        lines.append(f"     Why: {r['why']}")
        lines.append(f"     Next Step: {r['next_step']}\n")
    return "\n".join(lines)
