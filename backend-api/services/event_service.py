"""Domain services for creating and managing health events."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Dict, Tuple
from uuid import uuid4

from db.firebase_client import FirebaseClient
from models.events import (
    EventModel,
    EventQuery,
    EventValidationRequest,
    EventValidationResponse,
    HealthMetricIngestRequest,
)
from services.baseline_service import BaselineService

logger = logging.getLogger(__name__)


class EventService:
    """Service layer for health event operations."""

    @staticmethod
    def _to_event_model(data: Dict) -> EventModel:
        """Convert dictionary to EventModel."""
        return EventModel(**data)

    @staticmethod
    async def ingest_metrics(payload: HealthMetricIngestRequest, user_id: str) -> Tuple[EventModel, Dict]:
        """Store metrics as an event and return the record with anomaly analysis."""
        baseline_result = await BaselineService.evaluate_metrics(payload)

        event_id = str(uuid4())
        event_payload = {
            "id": event_id,
            "user_id": user_id,
            "metrics": payload.dict(),
            "is_abnormal": baseline_result["is_abnormal"],
            "anomalies": baseline_result["details"],
            "created_at": datetime.now(timezone.utc),
            "validated": None,
            "metadata": {"source": payload.source} if payload.source else {},
        }

        await FirebaseClient.create("events", event_id, event_payload)
        logger.info("Health event ingested", extra={"event_id": event_id, "is_abnormal": event_payload["is_abnormal"]})
        return EventService._to_event_model(event_payload), baseline_result

    @staticmethod
    async def list_events(query: EventQuery, user_id: str | None = None) -> list[EventModel]:
        """List events with optional filtering."""
        filters = []
        if user_id or query.user_id:
            filters.append(("user_id", "==", user_id or query.user_id))
        if query.validated is not None:
            filters.append(("validated", "==", query.validated))

        events = await FirebaseClient.query(
            collection="events",
            filters=filters if filters else None,
            order_by=("created_at", "DESCENDING"),
            limit=query.limit,
        )
        return [EventService._to_event_model(event) for event in events]

    @staticmethod
    async def validate_event(payload: EventValidationRequest) -> EventValidationResponse:
        """Update event validation status."""
        validated_at = datetime.now(timezone.utc)
        updated = await FirebaseClient.update(
            "events",
            payload.event_id,
            {"validated": payload.confirmed, "validated_at": validated_at}
        )
        if not updated:
            raise ValueError(f"Event {payload.event_id} not found")

        logger.info("Event validation updated", extra={"event_id": payload.event_id, "confirmed": payload.confirmed})
        return EventValidationResponse(
            event_id=payload.event_id,
            confirmed=payload.confirmed,
            updated_at=validated_at,
        )

    @staticmethod
    async def get_event(event_id: str) -> EventModel | None:
        """Retrieve a single event by ID."""
        event = await FirebaseClient.get("events", event_id)
        return EventService._to_event_model(event) if event else None
