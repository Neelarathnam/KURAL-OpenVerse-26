"""
Supabase-backed store — used when KURAL_USE_SUPABASE=1.
Mirrors the public API of store.py exactly so routers need no changes.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from app.config import get_settings
from app.models import (
    BurnoutLevel,
    ConversationSummary,
    EmotionalState,
    EmotionHistoryEntry,
    MessageAnalysis,
)

_client = None
_message_analyses: Dict[str, List[dict]] = {}


def add_message_analysis(conversation_id: str, analysis: MessageAnalysis) -> None:
    """Keep analysis details in process memory; core conversation data is in Supabase."""
    _message_analyses.setdefault(conversation_id, []).append(
        analysis.model_dump(by_alias=True)
    )


def get_message_analyses(conversation_id: str) -> Dict[str, dict]:
    return {
        entry["id"]: entry
        for entry in _message_analyses.get(conversation_id, [])
    }


def _sb():
    global _client
    if _client is None:
        from supabase import create_client

        s = get_settings()
        if not s.supabase_url or not s.supabase_key:
            raise RuntimeError(
                "KURAL_USE_SUPABASE=1 but SUPABASE_URL / SUPABASE_KEY are missing in backend/.env"
            )
        _client = create_client(s.supabase_url, s.supabase_key)
    return _client


def ping() -> dict:
    """Lightweight connectivity check used at startup and /health."""
    sb = _sb()
    res = sb.table("profiles").select("id").limit(1).execute()
    return {"ok": True, "profiles_reachable": True, "sample_count": len(res.data or [])}


def _to_state(row: dict) -> EmotionalState:
    return EmotionalState(
        Stress=row["stress"],
        Anxiety=row["anxiety"],
        **{"Depressive Affect": row["depressive_affect"]},
        **{"Positive Affect": row["positive_affect"]},
        **{"Cognitive Clarity": row["cognitive_clarity"]},
        **{"Social Connectedness": row["social_connectedness"]},
        Motivation=row["motivation"],
    )


def _time_ago(ts: str) -> str:
    from datetime import datetime, timezone

    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        delta = datetime.now(timezone.utc) - dt
        hours = int(delta.total_seconds() / 3600)
        if hours < 1:
            return "just now"
        if hours < 24:
            return f"{hours}h ago"
        return f"{hours // 24}d ago"
    except Exception:
        return "recently"


def _parse_burnout_level(value: object) -> BurnoutLevel:
    try:
        return BurnoutLevel(value) if value else BurnoutLevel.low
    except Exception:
        return BurnoutLevel.low


# ── Conversations ─────────────────────────────────────────────────────────────

def get_or_create_conversation(user_id: str, conversation_id: Optional[str] = None) -> str:
    sb = _sb()
    if conversation_id:
        res = (
            sb.table("conversations")
            .select("id")
            .eq("id", conversation_id)
            .eq("user_id", user_id)
            .execute()
        )
        if res.data:
            return conversation_id
    res = sb.table("conversations").insert({"user_id": user_id, "title": "New conversation"}).execute()
    if not res.data:
        raise RuntimeError("Failed to create conversation in Supabase")
    return res.data[0]["id"]


def add_message(
    user_id: str,
    conversation_id: str,
    role: str,
    content: str,
    emotion: Optional[str] = None,
    emotion_confidence: Optional[float] = None,
) -> dict:
    sb = _sb()
    if role == "user":
        conv = sb.table("conversations").select("title").eq("id", conversation_id).execute()
        if conv.data and (conv.data[0].get("title") or "New conversation") == "New conversation":
            title = content[:40] + ("..." if len(content) > 40 else "")
            sb.table("conversations").update({"title": title}).eq("id", conversation_id).execute()

    res = (
        sb.table("messages")
        .insert(
            {
                "conversation_id": conversation_id,
                "role": role,
                "content": content,
                "detected_emotion": emotion,
                "emotion_confidence": emotion_confidence,
            }
        )
        .execute()
    )
    row = res.data[0]
    return {
        "id": row["id"],
        "role": row["role"],
        "content": row["content"],
        "timestamp": row["created_at"],
        "emotion": row.get("detected_emotion"),
        "emotion_confidence": row.get("emotion_confidence"),
    }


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
    sb = _sb()
    d = vector.to_dict()

    # Count existing records to assign interaction_number
    count_res = sb.table("emotion_history").select("id", count="exact").eq("user_id", user_id).execute()
    interaction_number = (count_res.count or 0) + 1

    state_res = (
        sb.table("emotional_states")
        .insert(
            {
                "user_id": user_id,
                "stress": d["Stress"],
                "anxiety": d["Anxiety"],
                "depressive_affect": d["Depressive Affect"],
                "positive_affect": d["Positive Affect"],
                "cognitive_clarity": d["Cognitive Clarity"],
                "social_connectedness": d["Social Connectedness"],
                "motivation": d["Motivation"],
            }
        )
        .execute()
    )
    state_id = state_res.data[0]["id"]

    sb.table("emotion_history").insert(
        {
            "user_id": user_id,
            "emotion": emotion,
            "confidence": confidence,
            "emotional_state_id": state_id,
            "classifier": "roberta",
            "burnout_score": burnout_score,
            "burnout_level": burnout_level.value if hasattr(burnout_level, "value") else str(burnout_level),
            "interaction_number": interaction_number,
            "user_message": user_message,
            "recommendation": recommendation,
            "burnout_risk": burnout_risk,
        }
    ).execute()

    sb.table("burnout_predictions").insert(
        {
            "user_id": user_id,
            "level": burnout_level.value if hasattr(burnout_level, "value") else str(burnout_level),
            "score": burnout_score,
            "confidence": confidence,
        }
    ).execute()

    if conversation_id:
        sb.table("conversations").update(
            {
                "drift_state": drift_state or emotion,
                "last_emotion": emotion,
                "vector": d,
            }
        ).eq("id", conversation_id).execute()


def get_emotion_state_history(user_id: str) -> List[EmotionalState]:
    sb = _sb()
    res = (
        sb.table("emotional_states")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at")
        .execute()
    )
    return [_to_state(r) for r in (res.data or [])]


def get_emotion_history(user_id: str, limit: int = 50) -> List[EmotionHistoryEntry]:
    sb = _sb()
    res = (
        sb.table("emotion_history")
        .select("*, emotional_states(*)")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    entries = []
    for r in res.data or []:
        es = r.get("emotional_states") or {}
        if not es:
            continue
        entries.append(
            EmotionHistoryEntry(
                id=r["id"],
                timestamp=r["created_at"],
                emotion=r["emotion"],
                confidence=r["confidence"],
                vector=_to_state(es),
                burnout_score=float(r.get("burnout_score") or 0.0),
                burnout_level=_parse_burnout_level(r.get("burnout_level")),
                interaction_number=r.get("interaction_number"),
                user_message=r.get("user_message"),
                recommendation=r.get("recommendation"),
                burnout_risk=r.get("burnout_risk"),
            )
        )
    return entries


def get_conversation_messages(user_id: str, conversation_id: str) -> List[dict]:
    sb = _sb()
    conv = (
        sb.table("conversations")
        .select("id")
        .eq("id", conversation_id)
        .eq("user_id", user_id)
        .execute()
    )
    if not conv.data:
        return []
    res = (
        sb.table("messages")
        .select("*")
        .eq("conversation_id", conversation_id)
        .order("created_at")
        .execute()
    )
    return [
        {
            "id": r["id"],
            "role": r["role"],
            "content": r["content"],
            "timestamp": r["created_at"],
            "emotion": r.get("detected_emotion"),
            "emotion_confidence": r.get("emotion_confidence"),
        }
        for r in (res.data or [])
    ]


def get_conversation_summaries(user_id: str) -> List[ConversationSummary]:
    sb = _sb()
    res = (
        sb.table("conversations")
        .select("*")
        .eq("user_id", user_id)
        .order("updated_at", desc=True)
        .execute()
    )
    summaries = []
    for c in res.data or []:
        msg_count = (
            sb.table("messages")
            .select("id", count="exact")
            .eq("conversation_id", c["id"])
            .execute()
        )
        summaries.append(
            ConversationSummary(
                id=c["id"],
                preview=c.get("title") or "New conversation",
                emotion=c.get("last_emotion") or "neutral",
                time=_time_ago(c["created_at"]),
                messages=msg_count.count or 0,
                drift_state=c.get("drift_state"),
                vector=c.get("vector"),
            )
        )
    return summaries


def get_message_count(user_id: str) -> int:
    sb = _sb()
    convs = sb.table("conversations").select("id").eq("user_id", user_id).execute()
    conv_ids = [c["id"] for c in (convs.data or [])]
    if not conv_ids:
        return 0
    res = sb.table("messages").select("id", count="exact").in_("conversation_id", conv_ids).execute()
    return res.count or 0


def get_all_emotion_history() -> dict:
    sb = _sb()
    res = sb.table("emotion_history").select("*, emotional_states(*)").execute()
    result: dict = {}
    for r in res.data or []:
        uid = r["user_id"]
        es = r.get("emotional_states") or {}
        if not es:
            continue
        result.setdefault(uid, []).append(
            {
                "id": r["id"],
                "timestamp": r["created_at"],
                "emotion": r["emotion"],
                "confidence": r["confidence"],
                "vector": _to_state(es),
                "burnout_score": float(r.get("burnout_score") or 0.0),
                "burnout_level": _parse_burnout_level(r.get("burnout_level")),
            }
        )
    return result
