"""Service layer for interacting with the baseline model."""

from __future__ import annotations

import asyncio
import logging
from functools import partial

from models.baseline import baseline_model
from models.events import HealthMetricIngestRequest

logger = logging.getLogger(__name__)


class BaselineService:
    """Service layer for baseline health metric evaluation."""

    @staticmethod
    async def evaluate_metrics(payload: HealthMetricIngestRequest) -> dict:
        """Run the baseline abnormality detection."""
        loop = asyncio.get_running_loop()
        func = partial(
            baseline_model.is_abnormal,
            heart_rate=payload.heart_rate,
            hrv=payload.hrv,
            spo2=payload.spo2,
        )
        result = await loop.run_in_executor(None, func)
        return result

    @staticmethod
    async def schedule_model_update(user_id: str) -> None:
        """Placeholder for triggering asynchronous ML model updates."""
        # This will later call an ML pipeline that retrains personal baselines.
        logger.info("Scheduled model update", extra={"user_id": user_id})
        await asyncio.sleep(0)  # Yield control to the event loop
