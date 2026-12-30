"""
File-backed data store — persists to data/kural_store.json so data
survives backend restarts.
"""

from __future__ import annotations

import json
import os
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from app.models import (
    BurnoutLevel,
    ConversationSummary,
    EmotionalState,
    EmotionHistoryEntry,
    MessageAnalysis,
)

STORE_PATH = Path(__file__).resolve().parent.parent / "data" / "kural_store.json"
STORE_PATH.parent.mkdir(parents=True, exist_ok=True)

# ── In-memory state ──────────────────────────────────────────────────────────
_conversations: Dict[str, List[dict]] = defaultdict(list)
_emotion_history: Dict[str, List[dict]] = defaultdict(list)
_emotion_state_history: Dict[str, List[EmotionalState]] = defaultdict(list)
_conversation_vectors: Dict[str, dict] = {}
# keyed by conversation_id → list of MessageAnalysis dicts (serialised)
_message_analyses: Dict[str, List[dict]] = defaultdict(list)


# ── Persistence helpers ───────────────────────────────────────────────────────

def _save() -> None:
    data = {
        "conversations": {uid: convs for uid, convs in _conversations.items()},
        "emotion_history": {
            uid: [
                {
                    **{k: v for k, v in e.items() if k not in ("vector", "burnout_level")},
                    "vector": e["vector"].to_dict(),
                    "burnout_level": e["burnout_level"].value,
                }
                for e in entries
            ]
            for uid, entries in _emotion_history.items()
        },
        "conversation_vectors": _conversation_vectors,
        "message_analyses": {cid: entries for cid, entries in _message_analyses.items()},
    }
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f)


def _load() -> None:
    if not STORE_PATH.exists():
        return
    try:
        with open(STORE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        for uid, convs in data.get("conversations", {}).items():
            _conversations[uid] = convs

        for uid, entries in data.get("emotion_history", {}).items():
            for e in entries:
                vec_dict = e["vector"]
                vector = EmotionalState(
                    Stress=vec_dict["Stress"],
                    Anxiety=vec_dict["Anxiety"],
                    **{"Depressive Affect": vec_dict["Depressive Affect"]},
                    **{"Positive Affect": vec_dict["Positive Affect"]},
                    **{"Cognitive Clarity": vec_dict["Cognitive Clarity"]},
                    **{"Social Connectedness": vec_dict["Social Connectedness"]},
                    Motivation=vec_dict["Motivation"],
                )
                _emotion_history[uid].append({
                    **{k: v for k, v in e.items() if k not in ("vector", "burnout_level")},
                    "vector": vector,
                    "burnout_level": BurnoutLevel(e["burnout_level"]),
                })
                _emotion_state_history[uid].append(vector)

        _conversation_vectors.update(data.get("conversation_vectors", {}))

        for cid, entries in data.get("message_analyses", {}).items():
            _message_analyses[cid] = entries
    except Exception as exc:
        print(f"[KURAL] Store load failed ({exc}) — starting fresh")


_load()


# ── Helpers ───────────────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _time_ago(ts: str) -> str:
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        delta = datetime.now(timezone.utc) - dt
        hours = int(delta.total_seconds() / 3600)
        if hours < 1:
            return "just now"
        if hours < 24:
            return f"{hours}h ago"
        days = hours // 24
        return f"{days}d ago"
    except Exception:
        return "recently"


# ── Public API ────────────────────────────────────────────────────────────────

def get_or_create_conversation(user_id: str, conversation_id: Optional[str] = None) -> str:
    if conversation_id and any(c["id"] == conversation_id for c in _conversations[user_id]):
        return conversation_id
    new_id = conversation_id or f"c-{user_id[:4]}-{len(_conversations[user_id]) + 1}"
    _conversations[user_id].append({
        "id": new_id,
        "title": "New conversation",
        "created_at": _now_iso(),
        "messages": [],
    })
    _save()
    return new_id


def add_message(
    user_id: str,
    conversation_id: str,
    role: str,
    content: str,
    emotion: Optional[str] = None,
    emotion_confidence: Optional[float] = None,
) -> dict:
    msg = {
        "id": f"m-{user_id[:4]}-{sum(len(c['messages']) for c in _conversations[user_id]) + 1}",
        "role": role,
        "content": content,
        "timestamp": _now_iso(),
        "emotion": emotion,
        "emotion_confidence": emotion_confidence,
    }
    for conv in _conversations[user_id]:
        if conv["id"] == conversation_id:
            conv["messages"].append(msg)
            # Auto-title from first user message
            if role == "user" and conv.get("title") == "New conversation":
                conv["title"] = content[:40] + ("..." if len(content) > 40 else "")
            break
    _save()
    return msg


def add_emotion_record(
    user_id: str,
    emotion: str,
    confidence: float,
    vector: EmotionalState,
    burnout_score: float,
    burnout_level: BurnoutLevel,
    conversation_id: Optional[str] = None,
    drift_state: Optional[str] = None,
    user_message: Optional[str] = None,
    recommendation: Optional[str] = None,
    burnout_risk: Optional[str] = None,
) -> None:
    interaction_number = len(_emotion_history[user_id]) + 1
    _emotion_history[user_id].append({
        "id": f"eh-{interaction_number}",
        "timestamp": _now_iso(),
        "emotion": emotion,
        "confidence": confidence,
        "vector": vector,
        "burnout_score": burnout_score,
        "burnout_level": burnout_level,
        "interaction_number": interaction_number,
        "user_message": user_message,
        "recommendation": recommendation,
        "burnout_risk": burnout_risk,
    })
    _emotion_state_history[user_id].append(vector)
    if conversation_id:
        _conversation_vectors[conversation_id] = {
            "vector": vector.to_dict(),
            "drift_state": drift_state or emotion,
        }
    _save()


def get_emotion_state_history(user_id: str) -> List[EmotionalState]:
    return list(_emotion_state_history[user_id])


def get_emotion_history(user_id: str, limit: int = 50) -> List[EmotionHistoryEntry]:
    records = _emotion_history[user_id][-limit:]
    return [
        EmotionHistoryEntry(
            id=r["id"],
            timestamp=r["timestamp"],
            emotion=r["emotion"],
            confidence=r["confidence"],
            vector=r["vector"],
            burnout_score=r["burnout_score"],
            burnout_level=r["burnout_level"],
            interaction_number=r.get("interaction_number"),
            user_message=r.get("user_message"),
            recommendation=r.get("recommendation"),
            burnout_risk=r.get("burnout_risk"),
        )
        for r in reversed(records)
    ]


def get_conversation_messages(user_id: str, conversation_id: str) -> List[dict]:
    for conv in _conversations[user_id]:
        if conv["id"] == conversation_id:
            return conv["messages"]
    return []


def get_conversation_summaries(user_id: str) -> List[ConversationSummary]:
    summaries = []
    for conv in reversed(_conversations[user_id]):
        msgs = conv["messages"]
        if not msgs:
            continue
        user_msgs = [m for m in msgs if m["role"] == "user"]
        emotion = user_msgs[-1].get("emotion", "neutral") if user_msgs else "neutral"
        cv = _conversation_vectors.get(conv["id"], {})
        summaries.append(
            ConversationSummary(
                id=conv["id"],
                preview=conv.get("title") or (user_msgs[-1]["content"][:60] + "..." if user_msgs else "New conversation"),
                emotion=emotion,
                time=_time_ago(conv["created_at"]),
                messages=len(msgs),
                drift_state=cv.get("drift_state"),
                vector=cv.get("vector"),
            )
        )
    return summaries


def get_message_count(user_id: str) -> int:
    return sum(len(c["messages"]) for c in _conversations[user_id])


def get_all_emotion_history() -> dict:
    return dict(_emotion_history)


def add_message_analysis(conversation_id: str, analysis: MessageAnalysis) -> None:
    """Persist a MessageAnalysis permanently. Never overwrites — always appends."""
    _message_analyses[conversation_id].append(analysis.model_dump(by_alias=True))
    _save()


def get_message_analyses(conversation_id: str) -> Dict[str, dict]:
    """Return all analyses for a conversation keyed by assistant message id."""
    return {entry["id"]: entry for entry in _message_analyses[conversation_id]}
