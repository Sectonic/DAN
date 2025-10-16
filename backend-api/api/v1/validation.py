"""Endpoints allowing users to validate detected events."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from core.security import get_current_user
from models.events import EventValidationRequest, EventValidationResponse
from services.event_service import EventService

router = APIRouter(tags=["validation"])


@router.post("/validate", response_model=EventValidationResponse)
async def validate_health_event(
    payload: EventValidationRequest,
    user: dict = Depends(get_current_user),
) -> EventValidationResponse:
    user_id = user.get("uid") or user.get("user_id")
    event = await EventService.get_event(payload.event_id)
    if not event or (user_id and event.user_id != user_id):
        raise HTTPException(status_code=404, detail="Event not found")
    try:
        response = await EventService.validate_event(payload)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return response
