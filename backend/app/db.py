"""
db.py — single import point for all store functions.
Automatically uses Supabase when KURAL_USE_SUPABASE=1, otherwise file-backed store.
"""
from app.config import get_settings

if get_settings().use_supabase:
    from app.supabase_store import (  # noqa: F401
        get_or_create_conversation,
        add_message,
        add_emotion_record,
        get_emotion_state_history,
        get_emotion_history,
        get_conversation_messages,
        get_conversation_summaries,
        get_message_count,
        get_all_emotion_history,
        add_message_analysis,
        get_message_analyses,
        ping,
    )
else:
    from app.store import (  # noqa: F401
        get_or_create_conversation,
        add_message,
        add_emotion_record,
        get_emotion_state_history,
        get_emotion_history,
        get_conversation_messages,
        get_conversation_summaries,
        get_message_count,
        get_all_emotion_history,
        add_message_analysis,
        get_message_analyses,
    )

    def ping() -> dict:
        return {"ok": True, "mode": "file"}
