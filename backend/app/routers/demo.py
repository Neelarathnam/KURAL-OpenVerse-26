"""
Judge-friendly demonstration endpoints for OpenVerse '26.

Scenarios 1 and 4 run live RoBERTa inference on fixed prompts.
Scenarios 2 and 3 use clearly labeled synthetic multi-session history
so TEDA / ESI / ABRE can be demonstrated without authentic student data.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.models import ChatMessageResponse, ChatResponse, EmotionalState
from app.pipeline import run_pipeline

router = APIRouter(prefix="/demo", tags=["Demo"])


class DemoScenario(BaseModel):
    id: str
    title: str
    description: str
    input_text: Optional[str] = None
    uses_live_inference: bool
    uses_synthetic_history: bool
    label: str


class DemoRunRequest(BaseModel):
    scenario_id: str = Field(..., description="exam_stress | progressive_exhaustion | recovery | academic_confusion")


SCENARIOS: List[DemoScenario] = [
    DemoScenario(
        id="exam_stress",
        title="Scenario 1 - Examination Stress",
        description="Live RoBERTa inference on a single stressed academic message.",
        input_text=(
            "I have three exams next week, and I feel overwhelmed because "
            "I haven't completed my preparation."
        ),
        uses_live_inference=True,
        uses_synthetic_history=False,
        label="LIVE INFERENCE",
    ),
    DemoScenario(
        id="progressive_exhaustion",
        title="Scenario 2 - Progressive Academic Exhaustion",
        description=(
            "Clearly labeled synthetic multi-session history showing rising stress, "
            "falling motivation, emotional drift, ESI, and ABRE."
        ),
        input_text="I keep pushing through deadlines but I feel emptier every day.",
        uses_live_inference=True,
        uses_synthetic_history=True,
        label="SYNTHETIC HISTORY + LIVE CURRENT MESSAGE",
    ),
    DemoScenario(
        id="recovery",
        title="Scenario 3 - Emotional Recovery",
        description="Synthetic improving trajectory used to demonstrate recovery patterns.",
        input_text="I finally broke my study plan into smaller steps and I feel more hopeful today.",
        uses_live_inference=True,
        uses_synthetic_history=True,
        label="SYNTHETIC HISTORY + LIVE CURRENT MESSAGE",
    ),
    DemoScenario(
        id="academic_confusion",
        title="Scenario 4 - Academic Confusion",
        description="Live inference focused on confusion recognition and task decomposition support.",
        input_text=(
            "I am confused about where to start with this project. There are too many "
            "requirements and I cannot prioritise anything."
        ),
        uses_live_inference=True,
        uses_synthetic_history=False,
        label="LIVE INFERENCE",
    ),
]


def _state(**kwargs) -> EmotionalState:
    return EmotionalState(**kwargs)


SYNTHETIC_EXHAUSTION: List[EmotionalState] = [
    _state(
        Stress=0.42,
        Anxiety=0.38,
        **{"Depressive Affect": 0.30},
        **{"Positive Affect": 0.48},
        **{"Cognitive Clarity": 0.55},
        **{"Social Connectedness": 0.50},
        Motivation=0.52,
    ),
    _state(
        Stress=0.55,
        Anxiety=0.50,
        **{"Depressive Affect": 0.40},
        **{"Positive Affect": 0.38},
        **{"Cognitive Clarity": 0.42},
        **{"Social Connectedness": 0.40},
        Motivation=0.40,
    ),
    _state(
        Stress=0.68,
        Anxiety=0.62,
        **{"Depressive Affect": 0.52},
        **{"Positive Affect": 0.28},
        **{"Cognitive Clarity": 0.32},
        **{"Social Connectedness": 0.30},
        Motivation=0.28,
    ),
    _state(
        Stress=0.78,
        Anxiety=0.70,
        **{"Depressive Affect": 0.60},
        **{"Positive Affect": 0.20},
        **{"Cognitive Clarity": 0.25},
        **{"Social Connectedness": 0.22},
        Motivation=0.20,
    ),
]

SYNTHETIC_RECOVERY: List[EmotionalState] = [
    _state(
        Stress=0.72,
        Anxiety=0.68,
        **{"Depressive Affect": 0.58},
        **{"Positive Affect": 0.22},
        **{"Cognitive Clarity": 0.28},
        **{"Social Connectedness": 0.25},
        Motivation=0.24,
    ),
    _state(
        Stress=0.60,
        Anxiety=0.55,
        **{"Depressive Affect": 0.45},
        **{"Positive Affect": 0.35},
        **{"Cognitive Clarity": 0.40},
        **{"Social Connectedness": 0.38},
        Motivation=0.40,
    ),
    _state(
        Stress=0.48,
        Anxiety=0.42,
        **{"Depressive Affect": 0.35},
        **{"Positive Affect": 0.50},
        **{"Cognitive Clarity": 0.55},
        **{"Social Connectedness": 0.52},
        Motivation=0.55,
    ),
    _state(
        Stress=0.35,
        Anxiety=0.30,
        **{"Depressive Affect": 0.25},
        **{"Positive Affect": 0.65},
        **{"Cognitive Clarity": 0.68},
        **{"Social Connectedness": 0.62},
        Motivation=0.70,
    ),
]


def _scenario_map() -> Dict[str, DemoScenario]:
    return {s.id: s for s in SCENARIOS}


@router.get("/scenarios", response_model=List[DemoScenario])
async def list_scenarios() -> List[DemoScenario]:
    return SCENARIOS


@router.post("/run", response_model=ChatResponse)
async def run_demo(payload: DemoRunRequest) -> ChatResponse:
    scenario = _scenario_map().get(payload.scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Unknown scenario: {payload.scenario_id}")

    history: List[EmotionalState] = []
    labels: List[str] = []
    burnout_scores: List[float] = []
    synthetic = False

    if payload.scenario_id == "progressive_exhaustion":
        history = deepcopy(SYNTHETIC_EXHAUSTION)
        labels = ["neutral", "anxiety", "sadness", "anxiety"]
        burnout_scores = [0.35, 0.48, 0.62, 0.74]
        synthetic = True
    elif payload.scenario_id == "recovery":
        history = deepcopy(SYNTHETIC_RECOVERY)
        labels = ["anxiety", "sadness", "optimism", "joy"]
        burnout_scores = [0.70, 0.55, 0.40, 0.28]
        synthetic = True

    result = run_pipeline(
        scenario.input_text or "",
        emotion_history=history,
        emotion_labels=labels,
        burnout_scores=burnout_scores,
        is_first_interaction=len(history) == 0,
    )

    now = "2026-12-30T12:00:00Z"
    conversation_id = f"demo-{scenario.id}"

    return ChatResponse(
        conversation_id=conversation_id,
        user_message=ChatMessageResponse(
            id=f"{conversation_id}-user",
            role="user",
            content=scenario.input_text or "",
            timestamp=now,
            emotion=result["emotion"].emotion,
            emotionConfidence=result["emotion"].confidence,
        ),
        assistant_message=ChatMessageResponse(
            id=f"{conversation_id}-assistant",
            role="assistant",
            content=result["assistant_text"],
            timestamp=now,
            emotion=result["emotion"].emotion,
            emotionConfidence=result["emotion"].confidence,
        ),
        emotion=result["emotion"],
        emotional_state=result["emotional_state"],
        burnout=result["burnout"],
        drift_timeline=result["drift_timeline"],
        explanations=result["explanations"],
        recommendations=result["recommendations"],
        pipeline_mode=result["pipeline_mode"],
        teda=result.get("teda"),
        esi=result.get("esi"),
        abre=result.get("abre"),
        why_insight=result.get("why_insight"),
        is_crisis=bool(result.get("is_crisis")),
        synthetic=synthetic,
        scenario_id=scenario.id,
    )


@router.post("/reset")
async def reset_demo() -> dict:
    """Stateless demo reset acknowledgement for the UI."""
    return {
        "ok": True,
        "message": "Demo state cleared on the client. Scenarios remain available.",
        "scenarios": [s.id for s in SCENARIOS],
    }
