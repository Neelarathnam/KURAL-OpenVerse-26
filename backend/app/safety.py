"""
Safety module — independent crisis detection layer.
The 7D emotional model is NOT used for crisis detection.
This is a dedicated keyword + pattern based safety pathway.
"""
from __future__ import annotations
import re

CRISIS_PATTERNS = [
    r"\b(kill|killing)\s+(my|him|her|them|myself|yourself)\b",
    r"\bsuicid(e|al|ally)\b",
    r"\bself.?harm\b",
    r"\bcut(ting)?\s+myself\b",
    r"\bwant\s+to\s+die\b",
    r"\bdon.t\s+want\s+to\s+(live|be\s+alive)\b",
    r"\bend\s+(my|this)\s+life\b",
    r"\bno\s+reason\s+to\s+live\b",
    r"\bhopeless(ness)?\b.*\bdie\b",
    r"\bdie\b.*\bhopeless(ness)?\b",
]

CRISIS_RESPONSE = (
    "I hear that you're going through something really difficult right now. "
    "What you're feeling matters, and you don't have to face this alone.\n\n"
    "Please reach out to a crisis support line immediately:\n"
    "  • iCall (India): 9152987821\n"
    "  • Vandrevala Foundation: 1860-2662-345 (24/7)\n"
    "  • International Association for Suicide Prevention: https://www.iasp.info/resources/Crisis_Centres/\n\n"
    "If you are in immediate danger, please contact emergency services or go to your nearest hospital."
)


def check(text: str) -> dict:
    """
    Check text for crisis signals.
    Returns dict with 'is_crisis' bool and 'response' string.
    """
    text_lower = text.lower()
    for pattern in CRISIS_PATTERNS:
        if re.search(pattern, text_lower):
            return {"is_crisis": True, "response": CRISIS_RESPONSE}
    return {"is_crisis": False, "response": ""}
