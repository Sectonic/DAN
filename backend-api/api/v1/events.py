"""Endpoints to retrieve and inspect health events."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from core.security import get_current_user
from models.events import EventListResponse, EventModel, EventQuery
from services.event_service import EventService

router = APIRouter(tags=["events"])

@router.get("/events", response_model=EventListResponse)
async def fetch_events(
    query: EventQuery = Depends(),
    user: dict = Depends(get_current_user),
) -> EventListResponse:
    events = await EventService.list_events(query, user_id=user.get("uid") or user.get("user_id"))
    return EventListResponse(events=events)


@router.get("/events/{event_id}", response_model=EventModel)
async def fetch_event_by_id(
    event_id: str,
    user: dict = Depends(get_current_user),
) -> EventModel:
    event = await EventService.get_event(event_id)
    if not event or event.user_id != (user.get("uid") or user.get("user_id")):
        raise HTTPException(status_code=404, detail="Event not found")
    return event
