"""
KURAL — Explainable Emotion-Aware Conversational AI
FastAPI application entry point.

Run locally:
    cd E:\\CapeStone\\backend
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.pipeline import _try_load_roberta, get_pipeline_mode
from app.routers import analytics, auth_router, chat, demo, model


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start dependencies without blocking API availability on model loading."""

    async def load_model() -> None:
        loaded = await asyncio.to_thread(_try_load_roberta)
        if not loaded:
            print(
                "[KURAL] FATAL: RoBERTa model failed to load. "
                "Set KURAL_ROBERTA_MODEL_PATH to the correct model directory and restart."
            )
        else:
            print("[KURAL] Pipeline mode: roberta")

    asyncio.create_task(load_model())

    settings = get_settings()
    if settings.use_supabase:
        print(f"[KURAL] Supabase enabled → {settings.supabase_url}")
        try:
            from app.auth import ensure_demo_profiles
            from app.db import ping

            status = ping()
            print(f"[KURAL] Supabase connected: {status}")
            ensure_demo_profiles()
        except Exception as exc:
            print(f"[KURAL] Supabase connection FAILED: {exc}")
            print(
                "[KURAL] Run database/schema_kural_app.sql in the Supabase SQL Editor, "
                "then restart the backend."
            )
    else:
        print("[KURAL] Persistence: local file store (KURAL_USE_SUPABASE=0)")

    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Explainable Emotion-Aware Conversational AI for Academic Burnout Prediction "
            "using Emotion Drift Analysis (KURAL)."
        ),
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_origin_regex=settings.cors_origin_regex or None,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    prefix = settings.api_prefix
    app.include_router(auth_router.router, prefix=prefix)
    app.include_router(chat.router, prefix=prefix)
    app.include_router(analytics.router, prefix=prefix)
    app.include_router(model.router, prefix=prefix)
    app.include_router(demo.router, prefix=prefix)

    @app.exception_handler(RuntimeError)
    async def model_unavailable_handler(request: Request, exc: RuntimeError):
        return JSONResponse(
            status_code=503,
            content={"detail": str(exc), "error": "model_unavailable"},
        )

    @app.get("/")
    async def root():
        return {
            "name": settings.app_name,
            "version": settings.app_version,
            "docs": "/docs",
            "pipeline_mode": get_pipeline_mode(),
            "supabase": settings.use_supabase,
        }

    @app.get("/health")
    async def health():
        pipeline_mode = get_pipeline_mode()
        model_path = settings.roberta_path
        payload = {
            "status": "ok" if pipeline_mode == "roberta" else "degraded",
            "pipeline_mode": pipeline_mode,
            "inference_mode": (
                "roberta-large-7class"
                if pipeline_mode == "roberta"
                else "unavailable"
            ),
            "model_path": str(model_path),
            "model_present": (model_path / "model.safetensors").is_file()
            or (model_path / "pytorch_model.bin").is_file(),
            "modules": ["TEDA", "ESI", "ABRE", "XRE", "safety"],
            "supabase": settings.use_supabase,
            "edition": "KURAL-OpenVerse-26",
        }
        if settings.use_supabase:
            try:
                from app.db import ping

                payload["database"] = ping()
                if not payload["database"].get("ok"):
                    payload["status"] = "degraded"
            except Exception:
                payload["status"] = "degraded"
                payload["database"] = {"ok": False}
        return JSONResponse(
            status_code=200 if payload["status"] == "ok" else 503,
            content=payload,
        )

    return app


app = create_app()
