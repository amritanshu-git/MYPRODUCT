"""JWT-protected documentation-style endpoint for integration tests."""

import logging
from typing import Any, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.config.settings import Settings, get_settings
from app.dependencies.auth import JwtPayload
from app.enums.api_route import ApiRouteSegment
from app.enums.message_key import MessageKey

logger = logging.getLogger(__name__)


class SecureDocumentationResponse(BaseModel):
    """Payload proving the caller presented a valid JWT."""

    message_key: str
    api_title: str
    api_prefix: str
    jwt_subject: Optional[str] = None
    jwt_claims: dict[str, Any] = Field(default_factory=dict)


def create_secure_documentation_router() -> APIRouter:
    """
    Factory for the GET endpoint that requires a Bearer token (REST + JWT smoke test).
    """
    router = APIRouter(tags=["secure"])

    @router.get(
        f"/{ApiRouteSegment.SECURE_DOCUMENTATION.value}",
        response_model=SecureDocumentationResponse,
        summary="Protected documentation probe (JWT required)",
    )
    async def get_secure_documentation(
        claims: JwtPayload,
        settings: Settings = Depends(get_settings),
    ) -> SecureDocumentationResponse:
        """
        Return API metadata plus decoded JWT claims for verifying tokens end-to-end.
        """
        sub = claims.get("sub")
        if sub is not None:
            logger.info("Secure doc accessed subject=%s", sub)
        return SecureDocumentationResponse(
            message_key=MessageKey.SECURE_DOC_OK.value,
            api_title=settings.api_title,
            api_prefix=settings.api_prefix,
            jwt_subject=str(sub) if sub is not None else None,
            jwt_claims=dict(claims),
        )

    return router
