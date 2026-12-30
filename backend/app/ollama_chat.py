"""
KURAL Ollama Chat — context-aware empathetic responses using local LLM.
Falls back to template response if Ollama is unavailable.
"""
from __future__ import annotations
import hashlib
from typing import Optional
import requests

from app.models import BurnoutPrediction, EmotionalState

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2"
TIMEOUT = (2, 30)  # connection and response timeout in seconds

_SYSTEM_PROMPT = """You are KURAL, an empathetic academic wellbeing assistant built to support university students.
Your role is to listen, reflect, and gently guide — not to diagnose or prescribe.

Rules:
- Be warm, concise, and human. Max 3 sentences.
- Never use clinical language or diagnose.
- Never say "I'm just an AI".
- Always end with one open question to keep the conversation going.
- If burnout risk is High, gently suggest speaking to a counselor.
- If crisis signals are present, always provide helpline: iCall 9152987821."""


def _build_prompt(
    user_text: str,
    emotion: str,
    burnout: BurnoutPrediction,
    state: EmotionalState,
    is_first: bool,
) -> str:
    d = state.to_dict()
    s   = round(d["Stress"] * 100)
    a   = round(d["Anxiety"] * 100)
    p   = round(d["Positive Affect"] * 100)
    m   = round(d["Motivation"] * 100)
    cl  = round(d["Cognitive Clarity"] * 100)
    sc  = round(d["Social Connectedness"] * 100)
    dep = round(d["Depressive Affect"] * 100)

    context = f"""Student emotional profile:
- Detected emotion: {emotion}
- Burnout risk: {burnout.level.value} (score: {round(burnout.score * 100)}%)
- Stress: {s}% | Anxiety: {a}% | Depressive Affect: {dep}%
- Positive Affect: {p}% | Motivation: {m}% | Cognitive Clarity: {cl}% | Social: {sc}%
{"- First interaction: establish rapport, no trend language." if is_first else ""}

Student said: \"{user_text}\"

Respond as KURAL:"""
    return context


def _template_fallback(
    user_text: str,
    emotion: str,
    burnout: BurnoutPrediction,
    state: EmotionalState,
    is_first: bool,
) -> str:
    """Used when Ollama is not running."""
    from app.pipeline import generate_assistant_reply
    return generate_assistant_reply(user_text, emotion, burnout, state, is_first)


def generate_response(
    user_text: str,
    emotion: str,
    burnout: BurnoutPrediction,
    state: Optional[EmotionalState] = None,
    is_first: bool = False,
) -> str:
    if state is None:
        return _template_fallback(user_text, emotion, burnout, state, is_first)

    prompt = _build_prompt(user_text, emotion, burnout, state, is_first)

    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": f"{_SYSTEM_PROMPT}\n\n{prompt}",
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "num_predict": 150,
                },
            },
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
        response_text = resp.json().get("response", "").strip()
        return response_text or _template_fallback(user_text, emotion, burnout, state, is_first)
    except requests.exceptions.ConnectionError:
        # Ollama not running — silent fallback
        return _template_fallback(user_text, emotion, burnout, state, is_first)
    except Exception as e:
        print(f"[KURAL] Ollama error: {e}")
        return _template_fallback(user_text, emotion, burnout, state, is_first)
