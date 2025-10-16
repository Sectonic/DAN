"""Security utilities for Firebase authentication."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from starlette import status

from core.config import Settings, get_settings, resolve_credentials_path

try:  # pragma: no cover - optional dependency
    import firebase_admin
    from firebase_admin import auth, credentials
except ImportError:  # pragma: no cover - optional dependency
    firebase_admin = None  # type: ignore[assignment]
    auth = None  # type: ignore[assignment]
    credentials = None  # type: ignore[assignment]

logger = logging.getLogger(__name__)
_http_bearer = HTTPBearer(auto_error=False)


class FirebaseNotInitialized(RuntimeError):
    """Raised when Firebase Admin SDK is required but not initialized."""


def initialize_firebase_app(settings: Settings) -> None:
    """Initialize Firebase Admin SDK if credentials are available."""

    if firebase_admin is None:
        logger.warning("firebase_admin package not installed; token verification will run in stub mode")
        return

    if firebase_admin._apps:  # type: ignore[attr-defined]
        return

    credentials_path = resolve_credentials_path(settings.firebase_credentials_file)
    if credentials_path:
        cred = credentials.Certificate(str(credentials_path))  # type: ignore[operator]
    else:
        cred = credentials.ApplicationDefault()  # type: ignore[attr-defined]

    options: Dict[str, Any] = {}
    if settings.firebase_project_id:
        options["projectId"] = settings.firebase_project_id

    firebase_admin.initialize_app(cred, options or None)
    logger.info("Initialized Firebase app", extra={"options": options})


async def verify_firebase_token(token: str, settings: Settings) -> Dict[str, Any]:
    """Verify a Firebase ID token and return the decoded payload."""

    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing authentication token")

    if auth is None:
        if settings.environment.lower() == "production":
            raise FirebaseNotInitialized("firebase_admin is required in production")
        logger.debug("Stub token verification active; skipping Firebase call")
        # In development we echo the token for downstream services.
        return {"uid": "stub-user", "token": token}

    loop = asyncio.get_running_loop()
    try:
        decoded_token = await loop.run_in_executor(None, auth.verify_id_token, token)
        return decoded_token  # type: ignore[return-value]
    except Exception as exc:  # pragma: no cover - external SDK errors
        logger.exception("Failed to verify Firebase token")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication token") from exc


async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(_http_bearer),
    settings: Settings = Depends(get_settings),
) -> Dict[str, Any]:
    """FastAPI dependency that returns the authenticated Firebase user payload."""

    if not credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authorization header missing")

    try:
        decoded_token = await verify_firebase_token(credentials.credentials, settings)
    except FirebaseNotInitialized as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)) from exc

    request.state.user = decoded_token
    return decoded_token
