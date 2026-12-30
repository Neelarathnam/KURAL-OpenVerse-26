"""
Chat endpoint — runs the full KURAL analysis pipeline on each message.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.auth import get_current_user
from app.models import ChatMessageInput, ChatMessageResponse, ChatResponse, MessageAnalysis, UserResponse
from app.pipeline import run_pipeline
from app.db import (
    add_emotion_record,
    add_message,
    add_message_analysis,
    get_emotion_history,
    get_emotion_state_history,
    get_or_create_conversation,
)

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatMessageInput,
    user: UserResponse = Depends(get_current_user),
) -> ChatResponse:
    """
    Process a student message through the KURAL pipeline:
    emotion detection → 7D mapping → drift → burnout → XAI → recommendations.
    Interaction is stored AFTER the full pipeline completes so every record
    contains the final emotion, 7D vector, burnout score, and recommendation.
    """
    conversation_id = get_or_create_conversation(user.id, payload.conversation_id)

    # Load full history (vectors + labels + burnout scores) for drift labelling
    state_history = get_emotion_state_history(user.id)
    history_entries = get_emotion_history(user.id, limit=200)
    history_asc = list(reversed(history_entries))  # oldest first
    emotion_labels = [e.emotion for e in history_asc]
    burnout_scores_list = [e.burnout_score for e in history_asc]

    # Store user message
    user_msg = add_message(
        user_id=user.id,
        conversation_id=conversation_id,
        role="user",
        content=payload.content,
    )

    # interaction_number is 1-based; is_first is True only on the very first
    # message of this conversation (not the user's global history).
    interaction_number = len(history_asc) + 1

    # Run full AI pipeline — emotion, 7D, drift, burnout, XAI, recommendations
    result = run_pipeline(
        payload.content,
        emotion_history=state_history,
        emotion_labels=emotion_labels,
        burnout_scores=burnout_scores_list,
        is_first_interaction=(interaction_number == 1),
    )

    # Update user message with detected emotion
    user_msg["emotion"] = result["emotion"].emotion
    user_msg["emotion_confidence"] = result["emotion"].confidence

    # Persist complete interaction record AFTER full pipeline
    top_recommendation = result["recommendations"][0].title if result["recommendations"] else None
    drift_state = result["drift_timeline"][-1].dominant if result["drift_timeline"] else result["emotion"].emotion
    add_emotion_record(
        user_id=user.id,
        emotion=result["emotion"].emotion,
        confidence=result["emotion"].confidence,
        vector=result["emotional_state"],
        burnout_score=result["burnout"].score,
        burnout_level=result["burnout"].level,
        conversation_id=conversation_id,
        drift_state=drift_state,
        user_message=payload.content,
        recommendation=top_recommendation,
        burnout_risk=result["burnout"].level.value,
    )

    # Store assistant reply
    assistant_msg = add_message(
        user_id=user.id,
        conversation_id=conversation_id,
        role="assistant",
        content=result["assistant_text"],
        emotion=result["emotion"].emotion,
        emotion_confidence=result["emotion"].confidence,
    )

    # Build and persist the per-message MessageAnalysis (permanent, never overwritten)
    analysis = MessageAnalysis(
        id=assistant_msg["id"],
        conversation_id=conversation_id,
        user_id=user.id,
        session_id=conversation_id,
        interaction_number=interaction_number,
        timestamp=assistant_msg["timestamp"],
        user_message=payload.content,
        assistant_response=result["assistant_text"],
        emotion=result["emotion"].emotion,
        confidence=result["emotion"].confidence,
        vector=result["emotional_state"],
        drift_delta=result["drift_delta"],
        burnout_score=result["burnout"].score,
        burnout_risk=result["burnout"].level.value,
        recommendation=top_recommendation or "",
        explanations=result["explanations"],
    )
    add_message_analysis(conversation_id, analysis)

    return ChatResponse(
        conversation_id=conversation_id,
        user_message=ChatMessageResponse(
            id=user_msg["id"],
            role="user",
            content=user_msg["content"],
            timestamp=user_msg["timestamp"],
            emotion=user_msg["emotion"],
            emotionConfidence=user_msg["emotion_confidence"],
        ),
        assistant_message=ChatMessageResponse(
            id=assistant_msg["id"],
            role="assistant",
            content=assistant_msg["content"],
            timestamp=assistant_msg["timestamp"],
            emotion=assistant_msg["emotion"],
            emotionConfidence=assistant_msg["emotion_confidence"],
        ),
        emotion=result["emotion"],
        emotional_state=result["emotional_state"],
        burnout=result["burnout"],
        drift_timeline=result["drift_timeline"],
        explanations=result["explanations"],
        recommendations=result["recommendations"],
        pipeline_mode=result["pipeline_mode"],
        message_analysis=analysis,
        teda=result.get("teda"),
        esi=result.get("esi"),
        abre=result.get("abre"),
        why_insight=result.get("why_insight"),
        is_crisis=bool(result.get("is_crisis")),
        synthetic=False,
    )
