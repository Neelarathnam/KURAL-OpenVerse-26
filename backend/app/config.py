"""
KURAL application configuration loaded from environment variables.

All paths are resolved relative to the project root (E:\\CapeStone) unless
an absolute path is provided.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root: backend/app/config.py -> backend -> CapeStone
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
BACKEND_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Centralised settings for the KURAL FastAPI backend."""

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────────────────
    app_name: str = "KURAL API"
    app_version: str = "1.0.0"
    debug: bool = False
    api_prefix: str = "/api"

    # ── Security / JWT ───────────────────────────────────────────────────
    secret_key: str = Field(
        default="kural-dev-secret-change-in-production",
        description="HS256 signing key — override in production",
    )
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24 hours for demo

    # ── CORS ─────────────────────────────────────────────────────────────
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"
    cors_origin_regex: str = Field(
        default=r"^https://.*\.vercel\.app$",
        validation_alias="CORS_ORIGIN_REGEX",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    # ── ML Pipeline ──────────────────────────────────────────────────────
    roberta_model_path: str = Field(
        default="model/kural-roberta",
        validation_alias="KURAL_ROBERTA_MODEL_PATH",
    )
    roberta_model_id: str = Field(default="", validation_alias="KURAL_ROBERTA_MODEL_ID")
    hf_token: str = Field(default="", validation_alias="HF_TOKEN")
    emotion_history_window: int = 7  # interactions for drift analysis

    # ── Supabase (optional) ──────────────────────────────────────────────
    supabase_url: str = Field(default="", validation_alias="SUPABASE_URL")
    supabase_key: str = Field(default="", validation_alias="SUPABASE_KEY")
    use_supabase: bool = Field(default=False, validation_alias="KURAL_USE_SUPABASE")

    @field_validator("use_supabase", mode="before")
    @classmethod
    def parse_env_bool(cls, v: object) -> bool:
        if isinstance(v, str):
            return v.strip().lower() in ("1", "true", "yes", "on")
        return bool(v)

    # ── Paths ────────────────────────────────────────────────────────────
    datasets_dir: Path = Field(default=PROJECT_ROOT / "datasets")

    @property
    def roberta_path(self) -> Path:
        candidate = Path(self.roberta_model_path).expanduser()
        if candidate.is_absolute():
            return candidate.resolve()
        return (PROJECT_ROOT / candidate).resolve()


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()
