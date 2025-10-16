"""Baseline logic placeholder for personalized health insights."""

from __future__ import annotations

import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)


class BaselineModel:
    """Represents a simple rules-based baseline until ML models are integrated."""

    def __init__(self) -> None:
        # Placeholder thresholds; replace with learned baselines when models are available.
        self.heart_rate_range = (50, 110)
        self.hrv_min = 20
        self.spo2_min = 94

    def is_abnormal(self, *, heart_rate: float, hrv: float, spo2: float) -> Dict[str, Any]:
        """Return abnormality analysis for the provided metrics."""

        hr_abnormal = not (self.heart_rate_range[0] <= heart_rate <= self.heart_rate_range[1])
        hrv_abnormal = hrv < self.hrv_min
        spo2_abnormal = spo2 < self.spo2_min
        is_abnormal = hr_abnormal or hrv_abnormal or spo2_abnormal

        logger.debug(
            "Baseline evaluation completed",
            extra={
                "heart_rate": heart_rate,
                "hrv": hrv,
                "spo2": spo2,
                "hr_abnormal": hr_abnormal,
                "hrv_abnormal": hrv_abnormal,
                "spo2_abnormal": spo2_abnormal,
            },
        )

        return {
            "is_abnormal": is_abnormal,
            "details": {
                "heart_rate": hr_abnormal,
                "hrv": hrv_abnormal,
                "spo2": spo2_abnormal,
            },
        }


baseline_model = BaselineModel()
