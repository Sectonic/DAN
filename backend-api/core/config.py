from functools import lru_cache
import logging
import os
from pathlib import Path
from typing import Any, Dict

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration loaded from environment variables or .env."""

    environment: str = Field("development", description="Environment name, e.g. development, staging, production")
    debug: bool = Field(False, description="Enable debug mode")
    firebase_project_id: str | None = Field(
        default=None,
        description="Firebase project identifier used for client initialization",
    )
    firebase_credentials_file: str | None = Field(
        default=None,
        description="Path to a Firebase service account JSON credentials file",
    )
    log_level: str = Field("INFO", description="Root logger level")

    # Pydantic v2 config
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
    }

    @field_validator("log_level")
    @classmethod
    def _validate_log_level(cls, value: str) -> str:
        if value.upper() not in logging._nameToLevel:  # type: ignore[attr-defined]
            raise ValueError(f"Unsupported log level: {value}")
        return value.upper()


def configure_logging(settings: Settings) -> None:
    """Configure application logging based on settings."""

    log_config: Dict[str, Any] = {
        "level": settings.log_level,
        "format": "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    }

    if settings.debug:
        log_config["level"] = "DEBUG"

    logging.basicConfig(**log_config)
    logging.getLogger(__name__).debug("Logging configured", extra={"settings": settings.model_dump()})


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings instance."""

    settings = Settings()
    configure_logging(settings)
    return settings


def resolve_credentials_path(path: str | None) -> Path | None:
    """Resolve the Firebase credentials path if provided."""

    if not path:
        return None

    expanded = Path(os.path.expanduser(path)).resolve()
    if not expanded.exists():
        raise FileNotFoundError(f"Firebase credentials file not found at {expanded}")
    return expanded
