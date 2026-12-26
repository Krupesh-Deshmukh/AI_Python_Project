"""Analysis history and live dashboard statistics endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from app.models.schemas import HistoryDetail, HistorySummary, StatsResponse
from app.services.db_service import db_service
from app.services.ml_service import ml_service
from app.services.skill_service import skill_extractor

router = APIRouter(prefix="/api/v1", tags=["History & Stats"])


@router.get("/history", response_model=list[HistorySummary])
async def list_history(limit: int = Query(default=25, ge=1, le=100)) -> list[HistorySummary]:
    """Return recent saved analyses in reverse chronological order."""
    rows = db_service.list_history(limit=limit)
    return [HistorySummary(**row) for row in rows]


@router.get("/history/{analysis_id}", response_model=HistoryDetail)
async def get_history_item(analysis_id: int) -> HistoryDetail:
    """Return full saved analysis payload for reloading in the Live AI Demo."""
    item = db_service.get_history_detail(analysis_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis record #{analysis_id} not found.",
        )
    return HistoryDetail(**item)


@router.delete("/history/{analysis_id}")
async def delete_history_item(analysis_id: int) -> dict[str, str | int]:
    """Remove a saved analysis record from SQLite."""
    deleted = db_service.delete_history(analysis_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis record #{analysis_id} not found.",
        )
    return {"status": "deleted", "id": analysis_id}


@router.get("/stats", response_model=StatsResponse)
async def get_dashboard_stats() -> StatsResponse:
    """Return real aggregate usage statistics + actual ML evaluation metrics."""
    db_stats = db_service.get_stats()
    metrics = ml_service.metrics or {}
    return StatsResponse(
        **db_stats,
        roles_indexed=len(ml_service.list_roles()),
        skills_indexed=skill_extractor.total_skills,
        model_accuracy=metrics.get("holdout_accuracy"),
        model_f1_weighted=metrics.get("holdout_f1_weighted"),
        training_samples=metrics.get("total_samples"),
    )
