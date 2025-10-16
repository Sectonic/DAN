"""API version 1 router aggregation."""

from fastapi import APIRouter

from .events import router as events_router
from .health import router as health_router
from .validation import router as validation_router

router = APIRouter()
router.include_router(health_router)
router.include_router(events_router)
router.include_router(validation_router)
