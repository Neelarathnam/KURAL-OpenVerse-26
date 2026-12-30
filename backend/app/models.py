"""
Pydantic schemas for the KURAL API.

Aligned with the frontend types in frontend/src/data/demo.ts so that
responses can be consumed directly by the React dashboard.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, EmailStr, Field


# ── Enumerations ─────────────────────────────────────────────────────────────

class UserRole(str, Enum):
    student = "student"
    admin = "admin"


class BurnoutLevel(str, Enum):
    low = "Low"
    medium = "Medium"
    high = "High"
    # Backward compatibility aliases for older code paths and persisted data.
    mild = "Medium"
    moderate = "Medium"


class RecommendationPriority(str, Enum):
    high = "High"
    medium = "Medium"
    low = "Low"


# ── 7-Dimensional Emotional State ────────────────────────────────────────────

EMOTION_DIMS = [
    "Stress",
    "Anxiety",
    "Depressive Affect",
    "Positive Affect",
    "Cognitive Clarity",
    "Social Connectedness",
    "Motivation",
]


class EmotionalState(BaseModel):
    """Seven-dimensional emotional vector, each dimension in [0, 1]."""

    Stress: float = Field(ge=0.0, le=1.0)
    Anxiety: float = Field(ge=0.0, le=1.0)
    Depressive_Affect: float = Field(ge=0.0, le=1.0, alias="Depressive Affect")
    Positive_Affect: float = Field(ge=0.0, le=1.0, alias="Positive Affect")
    Cognitive_Clarity: float = Field(ge=0.0, le=1.0, alias="Cognitive Clarity")
    Social_Connectedness: float = Field(ge=0.0, le=1.0, alias="Social Connectedness")
    Motivation: float = Field(ge=0.0, le=1.0)

    model_config = {"populate_by_name": True, "serialize_by_alias": True}

    def to_dict(self) -> Dict[str, float]:
        return {
            "Stress": self.Stress,
            "Anxiety": self.Anxiety,
            "Depressive Affect": self.Depressive_Affect,
            "Positive Affect": self.Positive_Affect,
            "Cognitive Clarity": self.Cognitive_Clarity,
            "Social Connectedness": self.Social_Connectedness,
            "Motivation": self.Motivation,
        }


# ── User / Auth ──────────────────────────────────────────────────────────────

class UserBase(BaseModel):
    name: str
    email: EmailStr
    college: Optional[str] = None
    department: Optional[str] = None
    role: UserRole = UserRole.student


class UserCreate(UserBase):
    password: str = Field(min_length=4)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ── Chat ─────────────────────────────────────────────────────────────────────

class ChatMessageInput(BaseModel):
    content: str = Field(min_length=1, max_length=4000)
    conversation_id: Optional[str] = None


class EmotionLabel(BaseModel):
    emotion: str
    score: float = Field(ge=0.0, le=1.0)


class EmotionPrediction(BaseModel):
    emotion: str                          # primary label
    confidence: float = Field(ge=0.0, le=1.0)
    probabilities: Dict[str, float]       # raw 7D scores
    secondary_emotions: List[EmotionLabel] = Field(default_factory=list)  # ranked co-emotions
    vector: EmotionalState
    classifier: str = "heuristic"  # "heuristic" | "roberta"


class DriftPoint(BaseModel):
    day: str
    date: str
    Stress: float
    Anxiety: float
    Depressive_Affect: float = Field(alias="Depressive Affect")
    Positive_Affect: float = Field(alias="Positive Affect")
    Cognitive_Clarity: float = Field(alias="Cognitive Clarity")
    Social_Connectedness: float = Field(alias="Social Connectedness")
    Motivation: float
    dominant: str
    emotion: Optional[str] = None
    burnout_score: Optional[float] = None
    interaction_index: Optional[int] = None

    model_config = {"populate_by_name": True, "serialize_by_alias": True}


class BurnoutPrediction(BaseModel):
    level: BurnoutLevel
    score: float = Field(ge=0.0, le=1.0, description="Continuous burnout severity")
    confidence: float = Field(ge=0.0, le=1.0)
    forecast_7d: Optional[float] = Field(
        default=None, description="Projected burnout score in 7 days"
    )


class XAIExplanation(BaseModel):
    title: str
    body: str


class Recommendation(BaseModel):
    id: str
    title: str
    category: str
    description: str
    impact: str
    priority: RecommendationPriority
    duration: str
    icon: str


class ChatMessageResponse(BaseModel):
    id: str
    role: Literal["user", "assistant"]
    content: str
    timestamp: str
    emotion: Optional[str] = None
    emotion_confidence: Optional[float] = Field(default=None, alias="emotionConfidence")

    model_config = {"populate_by_name": True, "serialize_by_alias": True}


class ChatResponse(BaseModel):
    conversation_id: str
    user_message: ChatMessageResponse
    assistant_message: ChatMessageResponse
    emotion: EmotionPrediction
    emotional_state: EmotionalState
    burnout: BurnoutPrediction
    drift_timeline: List[DriftPoint]
    explanations: List[XAIExplanation]
    recommendations: List[Recommendation]
    pipeline_mode: str = "heuristic"
    message_analysis: Optional[MessageAnalysis] = None
    teda: Optional[Dict[str, Any]] = None
    esi: Optional[Dict[str, Any]] = None
    abre: Optional[Dict[str, Any]] = None
    why_insight: Optional[Dict[str, Any]] = None
    is_crisis: bool = False
    synthetic: bool = False
    scenario_id: Optional[str] = None


# ── Analytics ────────────────────────────────────────────────────────────────

class WeeklyTrendPoint(BaseModel):
    day: str
    stress: float
    anxiety: float
    positive: float
    motivation: float


class DashboardStats(BaseModel):
    current_burnout_score: float
    burnout_level: BurnoutLevel
    emotional_state: EmotionalState
    weekly_trend: List[WeeklyTrendPoint]
    drift_timeline: List[DriftPoint]
    recommendations: List[Recommendation]
    explanations: List[XAIExplanation] = Field(default_factory=list)
    conversation_count: int
    last_emotion: Optional[str] = None
    teda: Optional[Dict[str, Any]] = None
    esi: Optional[Dict[str, Any]] = None
    abre: Optional[Dict[str, Any]] = None
    why_insight: Optional[Dict[str, Any]] = None


class DriftDelta(BaseModel):
    """Per-dimension change vs the immediately previous interaction."""
    Stress: float
    Anxiety: float
    Depressive_Affect: float = Field(alias="Depressive Affect")
    Positive_Affect: float = Field(alias="Positive Affect")
    Cognitive_Clarity: float = Field(alias="Cognitive Clarity")
    Social_Connectedness: float = Field(alias="Social Connectedness")
    Motivation: float

    model_config = {"populate_by_name": True, "serialize_by_alias": True}

    def to_dict(self) -> Dict[str, float]:
        return {
            "Stress": self.Stress,
            "Anxiety": self.Anxiety,
            "Depressive Affect": self.Depressive_Affect,
            "Positive Affect": self.Positive_Affect,
            "Cognitive Clarity": self.Cognitive_Clarity,
            "Social Connectedness": self.Social_Connectedness,
            "Motivation": self.Motivation,
        }


class MessageAnalysis(BaseModel):
    """Complete emotional analysis stored permanently for one assistant message."""
    id: str                          # matches assistant message id
    conversation_id: str
    user_id: str
    session_id: str
    interaction_number: int
    timestamp: str
    user_message: str
    assistant_response: str
    emotion: str
    confidence: float
    vector: EmotionalState           # full 7D vector
    drift_delta: DriftDelta          # delta vs previous interaction
    burnout_score: float
    burnout_risk: str                # Low / Medium / High
    recommendation: str
    explanations: List[XAIExplanation]


class MessageAnalysisResponse(BaseModel):
    analyses: Dict[str, MessageAnalysis]  # keyed by assistant message id


class EmotionHistoryEntry(BaseModel):
    id: str
    timestamp: str
    emotion: str
    confidence: float
    vector: EmotionalState
    burnout_score: float
    burnout_level: BurnoutLevel
    interaction_number: Optional[int] = None
    user_message: Optional[str] = None
    recommendation: Optional[str] = None
    burnout_risk: Optional[str] = None


class EmotionHistoryResponse(BaseModel):
    entries: List[EmotionHistoryEntry]
    total: int


class ConversationSummary(BaseModel):
    id: str
    preview: str
    emotion: str
    time: str
    messages: int
    drift_state: Optional[str] = None
    vector: Optional[Dict[str, float]] = None


class AdminHighRiskStudent(BaseModel):
    id: str
    risk: BurnoutLevel
    stress: float
    dept: str


class AdminWeeklyReport(BaseModel):
    week: str
    burnout: float
    conversations: int


class EmotionDistribution(BaseModel):
    name: str
    value: float


class AdminStatsResponse(BaseModel):
    total_students: int
    active_users: int
    avg_burnout: float
    common_emotions: List[EmotionDistribution]
    high_risk: List[AdminHighRiskStudent]
    weekly_reports: List[AdminWeeklyReport]
    pipeline_mode: str
