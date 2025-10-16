"""Endpoints responsible for ingesting health metrics."""

from __future__ import annotations

import logging

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

from core.security import get_current_user
from models.events import EventIngestResponse, HealthMetricIngestRequest
from services.baseline_service import BaselineService
from services.event_service import EventService

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


def _extract_user_id(user: dict) -> str:
    user_id = user.get("uid") or user.get("user_id") or user.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Authenticated user id missing from token")
    return str(user_id)


@router.post("/ingest", response_model=EventIngestResponse, status_code=201)
async def ingest_health_metrics(
    payload: HealthMetricIngestRequest,
    background_tasks: BackgroundTasks,
    user: dict = Depends(get_current_user),
) -> EventIngestResponse:
    """Ingest raw health metrics and create an event."""

    user_id = _extract_user_id(user)
    event, analysis = await EventService.ingest_metrics(payload, user_id=user_id)

    if analysis.get("is_abnormal"):
        logger.warning("Abnormal metrics detected", extra={"event_id": event.id, "user_id": user_id})

    # Placeholder background task for retraining the personalized baseline/ML models.
    background_tasks.add_task(BaselineService.schedule_model_update, user_id=user_id)

    return EventIngestResponse(event=event)
