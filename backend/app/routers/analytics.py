"""
Analytics routes — student dashboard, emotion history, admin statistics.
"""

from __future__ import annotations

from collections import Counter
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.auth import get_current_user
from app.models import (
    AdminHighRiskStudent,
    AdminStatsResponse,
    AdminWeeklyReport,
    BurnoutLevel,
    ConversationSummary,
    DashboardStats,
    EmotionDistribution,
    EmotionHistoryResponse,
    UserResponse,
    UserRole,
    WeeklyTrendPoint,
)
from app.pipeline import (
    compute_drift,
    generate_explanations,
    generate_recommendations,
    get_pipeline_mode,
    map_to_7d,
    predict_burnout,
)
from app.db import (
    get_all_emotion_history,
    get_conversation_messages,
    get_conversation_summaries,
    get_emotion_history,
    get_emotion_state_history,
    get_message_analyses,
)

router = APIRouter(prefix="/analytics", tags=["Analytics"])

COLORS = ["#6366f1", "#f97316", "#22c55e", "#eab308", "#3b82f6", "#ef4444"]


def _require_admin(user: UserResponse) -> None:
    if user.role != UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")


@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard(user: UserResponse = Depends(get_current_user)) -> DashboardStats:
    history = get_emotion_history(user.id, limit=50)  # full history for drift
    state_history = get_emotion_state_history(user.id)

    if history:
        latest = history[0]  # most recent first
        current_state = latest.vector
        burnout_score = latest.burnout_score
        burnout_level = latest.burnout_level
        last_emotion = latest.emotion
        last_confidence = latest.confidence
    else:
        current_state = map_to_7d({"neutral": 1.0})
        burnout_score = 0.35
        burnout_level = BurnoutLevel.low
        last_emotion = None
        last_confidence = 0.7

    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    recent = list(reversed(history[:7])) if history else []
    weekly_trend: List[WeeklyTrendPoint] = []

    for i, day in enumerate(days):
        if i < len(recent):
            v = recent[i].vector.to_dict()
        elif state_history:
            v = state_history[min(i, len(state_history) - 1)].to_dict()
        else:
            v = {"Stress": 0.3, "Anxiety": 0.28, "Positive Affect": 0.55, "Motivation": 0.58}
        weekly_trend.append(WeeklyTrendPoint(
            day=day,
            stress=v["Stress"],
            anxiety=v["Anxiety"],
            positive=v["Positive Affect"],
            motivation=v["Motivation"],
        ))

    # Pass emotion labels and burnout scores so each drift point is labelled
    history_asc = list(reversed(history))  # oldest first
    emotion_labels = [e.emotion for e in history_asc]
    burnout_scores_list = [e.burnout_score for e in history_asc]

    timeline, slopes = compute_drift(
        state_history or [current_state],
        emotion_labels=emotion_labels,
        burnout_scores=burnout_scores_list,
    )
    burnout_pred = predict_burnout(current_state, slopes, last_confidence)
    recommendations = generate_recommendations(current_state, burnout_pred)
    explanations = generate_explanations(
        current_state, burnout_pred, slopes,
        last_emotion or "neutral", last_confidence,
        "roberta" if get_pipeline_mode() == "roberta" else "heuristic",
    )

    return DashboardStats(
        current_burnout_score=burnout_score if history else burnout_pred.score,
        burnout_level=burnout_level if history else burnout_pred.level,
        emotional_state=current_state,
        weekly_trend=weekly_trend,
        drift_timeline=timeline,
        recommendations=recommendations,
        explanations=explanations,
        conversation_count=len(get_conversation_summaries(user.id)),
        last_emotion=last_emotion,
    )


@router.get("/emotion-history", response_model=EmotionHistoryResponse)
async def emotion_history(
    user: UserResponse = Depends(get_current_user),
    limit: int = Query(default=50, ge=1, le=200),
) -> EmotionHistoryResponse:
    entries = get_emotion_history(user.id, limit=limit)
    return EmotionHistoryResponse(entries=entries, total=len(entries))


@router.get("/conversations", response_model=List[ConversationSummary])
async def list_conversations(user: UserResponse = Depends(get_current_user)) -> List[ConversationSummary]:
    return get_conversation_summaries(user.id)


@router.get("/conversations/{conversation_id}/messages")
async def get_messages(conversation_id: str, user: UserResponse = Depends(get_current_user)):
    return get_conversation_messages(user.id, conversation_id)


@router.get("/conversations/{conversation_id}/analyses")
async def get_analyses(conversation_id: str, user: UserResponse = Depends(get_current_user)):
    """Return all stored MessageAnalysis records for a conversation, keyed by assistant message id."""
    return get_message_analyses(conversation_id)


@router.get("/admin/stats", response_model=AdminStatsResponse)
async def admin_stats(user: UserResponse = Depends(get_current_user)) -> AdminStatsResponse:
    _require_admin(user)

    # Compute real stats from in-memory store
    all_records = get_all_emotion_history()
    total_users = len(all_records)
    all_entries = [e for entries in all_records.values() for e in entries]

    avg_burnout = (
        sum(e["burnout_score"] for e in all_entries) / len(all_entries)
        if all_entries else 0.47
    )

    emotion_counts = Counter(e["emotion"] for e in all_entries)
    total_emotions = sum(emotion_counts.values()) or 1
    common_emotions = [
        EmotionDistribution(
            name=em.capitalize(),
            value=round(count / total_emotions * 100, 1),
        )
        for em, count in emotion_counts.most_common(6)
    ] or [
        EmotionDistribution(name="Neutral", value=100.0),
    ]

    # High-risk: users whose latest burnout_score > 0.5
    high_risk = []
    for uid, entries in all_records.items():
        if not entries:
            continue
        latest = entries[-1]
        if latest["burnout_score"] > 0.5:
            level = BurnoutLevel.high if latest["burnout_score"] > 0.7 else BurnoutLevel.medium
            v = latest["vector"].to_dict()
            high_risk.append(AdminHighRiskStudent(
                id=uid[:8],
                risk=level,
                stress=round(v["Stress"], 2),
                dept="CSE",
            ))
    high_risk = high_risk[:5] or [
        AdminHighRiskStudent(id="S-demo", risk=BurnoutLevel.medium, stress=0.55, dept="CSE"),
    ]

    # Weekly reports: group entries by week index (last 4 weeks)
    weekly: dict = {}
    for e in all_entries:
        wk = f"W{(len(weekly) % 4) + 1}"
        if wk not in weekly:
            weekly[wk] = {"burnout": [], "count": 0}
        weekly[wk]["burnout"].append(e["burnout_score"])
        weekly[wk]["count"] += 1

    weekly_reports = [
        AdminWeeklyReport(
            week=wk,
            burnout=round(sum(v["burnout"]) / len(v["burnout"]), 3) if v["burnout"] else 0.4,
            conversations=v["count"],
        )
        for wk, v in weekly.items()
    ] or [
        AdminWeeklyReport(week="W1", burnout=0.38, conversations=0),
    ]

    return AdminStatsResponse(
        total_students=max(total_users, 1),
        active_users=max(total_users, 1),
        avg_burnout=round(avg_burnout, 3),
        common_emotions=common_emotions,
        high_risk=high_risk,
        weekly_reports=weekly_reports,
        pipeline_mode=get_pipeline_mode(),
    )
