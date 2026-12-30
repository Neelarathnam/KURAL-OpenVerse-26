"""Endpoint for managing the RoBERTa classifier."""

from fastapi import APIRouter

from app.config import get_settings
from app.pipeline import get_pipeline_mode, reload_roberta_model

router = APIRouter(prefix="/model", tags=["Model"])


@router.get("/status")
async def model_status() -> dict:
    settings = get_settings()
    return {
        "pipeline_mode": get_pipeline_mode(),
        "roberta_model_path": str(settings.roberta_path),
    }


@router.post("/reload")
async def reload_model() -> dict:
    loaded = reload_roberta_model()
    return {
        "loaded": loaded,
        "pipeline_mode": get_pipeline_mode(),
    }
