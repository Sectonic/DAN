"""Pydantic data models for health events."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class HealthMetricIngestRequest(BaseModel):
    heart_rate: float = Field(..., gt=0, description="Heart rate measurement in BPM")
    hrv: float = Field(..., gt=0, description="Heart rate variability (ms)")
    spo2: float = Field(..., ge=0, le=100, description="Blood oxygen saturation percentage")
    timestamp: datetime = Field(..., description="Timestamp when the measurement was recorded")
    source: Optional[str] = Field(None, description="Origin of the measurement, e.g. wearable device name")


class EventModel(BaseModel):
    id: str
    user_id: str
    metrics: Dict[str, Any]
    is_abnormal: bool
    anomalies: Dict[str, bool]
    created_at: datetime
    validated: Optional[bool] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class EventIngestResponse(BaseModel):
    event: EventModel


class EventValidationRequest(BaseModel):
    event_id: str = Field(..., description="Unique identifier of the event to validate")
    confirmed: bool = Field(..., description="Whether the user confirmed the event as accurate")


class EventValidationResponse(BaseModel):
    event_id: str
    confirmed: bool
    updated_at: datetime


class EventListResponse(BaseModel):
    events: list[EventModel]


class EventQuery(BaseModel):
    user_id: Optional[str] = None
    limit: int = Field(10, gt=0, le=100)
    validated: Optional[bool] = None
