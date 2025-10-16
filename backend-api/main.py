"""FastAPI application entrypoint for the health automation backend."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api import api_router
from core.config import Settings, get_settings
from core.security import initialize_firebase_app

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    settings = get_settings()
    initialize_firebase_app(settings)
    logger.info("Application startup complete")
    yield
    # Shutdown
    logger.info("Application shutting down")


def create_application(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    app = FastAPI(
        title="Health Automation API",
        version="0.1.0",
        description="Backend core engine powering health automation workflows",
        debug=settings.debug,
        lifespan=lifespan,
    )

    app.include_router(api_router)

    @app.get("/health", tags=["system"], summary="Health check")
    async def health_check() -> dict:
        return {"status": "ok", "environment": settings.environment}

    return app


app = create_application()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
