"""Metadata, health, sample data, roles, and ML evaluation endpoints."""

from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter

from app.config.settings import settings
from app.models.schemas import HealthResponse
from app.services.db_service import db_service
from app.services.ml_service import ml_service
from app.services.skill_service import skill_extractor

router = APIRouter(prefix="/api/v1", tags=["Metadata"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Check backend, ML model artifacts, and SQLite readiness."""
    return HealthResponse(
        status="ok" if ml_service.model_loaded and db_service.is_ready() else "degraded",
        app_name=settings.app_name,
        version=settings.app_version,
        model_loaded=ml_service.model_loaded,
        database_ready=db_service.is_ready(),
        roles_indexed=len(ml_service.list_roles()),
        skills_indexed=skill_extractor.total_skills,
    )


@router.get("/roles")
async def get_roles() -> list[dict[str, Any]]:
    """Return all indexed career tracks and their core/preferred skills."""
    return ml_service.list_roles()


@router.get("/samples")
async def get_samples() -> list[dict[str, Any]]:
    """Return curated sample resumes and job descriptions for one-click live demos."""
    if not settings.samples_json.exists():
        return []
    return json.loads(settings.samples_json.read_text(encoding="utf-8"))


@router.get("/model-info")
async def get_model_info() -> dict[str, Any]:
    """Return genuine saved evaluation metrics from backend/scripts/train_model.py."""
    return ml_service.metrics or {}
