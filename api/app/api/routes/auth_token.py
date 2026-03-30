"""Development-only token issuance (disabled outside configured environments)."""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from jose import jwt
from pydantic import BaseModel, Field

from app.config.settings import Settings, get_settings
from app.enums.api_route import ApiRouteSegment
from app.enums.app_environment import AppEnvironment
from app.enums.message_key import MessageKey

logger = logging.getLogger(__name__)


class DevTokenRequest(BaseModel):
    """Minimal body for requesting a signed test token."""

    subject: str = Field(default="smoke-test-user", min_length=1, max_length=128)


class DevTokenResponse(BaseModel):
    """Signed JWT and metadata for local testing."""

    message_key: str
    access_token: str
    token_type: str = "bearer"
    expires_in_seconds: int


def create_auth_token_router() -> APIRouter:
    """
    Factory for POST /auth/token when ENABLE_DEV_TOKEN_ENDPOINT and non-production env.
    """
    router = APIRouter(tags=["auth"])

    @router.post(
        f"/{ApiRouteSegment.AUTH_TOKEN.value}",
        response_model=DevTokenResponse,
        summary="Issue a short-lived JWT (development / staging only)",
    )
    async def post_dev_token(
        body: DevTokenRequest,
        settings: Settings = Depends(get_settings),
    ) -> DevTokenResponse:
        """
        Create a signed JWT for calling protected routes (not enabled in production).
        """
        if not settings.enable_dev_token_endpoint:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Token endpoint disabled",
            )
        if settings.app_env == AppEnvironment.PRODUCTION:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Token endpoint disabled in production",
            )

        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.jwt_access_token_expire_minutes
        )
        to_encode: dict[str, Any] = {
            "sub": body.subject,
            "exp": expire,
        }
        token = jwt.encode(
            to_encode,
            settings.jwt_secret,
            algorithm=settings.jwt_algorithm,
        )
        logger.info("Issued dev token for subject=%s", body.subject)
        return DevTokenResponse(
            message_key=MessageKey.DEV_TOKEN_ISSUED.value,
            access_token=token,
            expires_in_seconds=settings.jwt_access_token_expire_minutes * 60,
        )

    return router
