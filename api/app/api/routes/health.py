"""Public health and readiness endpoints."""

import logging
from typing import Any, Optional

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from app.config.settings import Settings, get_settings
from app.core.mongo_client import get_mongo_database
from app.core.mysql_pool import ping_mysql_pool
from app.enums.api_route import ApiRouteSegment
from app.enums.message_key import MessageKey

logger = logging.getLogger(__name__)


class HealthResponse(BaseModel):
    """Standard health payload returned to monitors and the UI."""

    message_key: str = Field(..., description="Stable key for clients")
    status: str
    services: dict[str, Any] = Field(default_factory=dict)


def create_health_router() -> APIRouter:
    """
    Factory that builds the router for unauthenticated health checks.
    """
    router = APIRouter(tags=["health"])

    @router.get(
        f"/{ApiRouteSegment.HEALTH.value}",
        response_model=HealthResponse,
        summary="Liveness / readiness probe",
    )
    async def get_health(
        request: Request,
        settings: Settings = Depends(get_settings),
    ) -> HealthResponse:
        """
        Report process health and best-effort dependency status (MySQL, Mongo, Redis).
        """
        services: dict[str, Any] = {}

        mysql_pool = getattr(request.app.state, "mysql_pool", None)
        if mysql_pool is not None:
            try:
                services["mysql"] = ping_mysql_pool(mysql_pool)
            except Exception as exc:  # noqa: BLE001
                logger.exception("MySQL health check failed: %s", exc)
                services["mysql"] = {"status": "error", "detail": str(exc)}
        else:
            services["mysql"] = {"status": "not_configured"}

        mongo_client = getattr(request.app.state, "mongo_client", None)
        mongo_db = get_mongo_database(mongo_client, settings)
        if mongo_db is not None:
            try:
                await mongo_db.command("ping")
                services["mongodb"] = {"status": "up"}
            except Exception as exc:  # noqa: BLE001
                logger.exception("MongoDB health check failed: %s", exc)
                services["mongodb"] = {"status": "error", "detail": str(exc)}
        else:
            services["mongodb"] = {"status": "not_configured"}

        redis_client: Optional[Any] = getattr(request.app.state, "redis_client", None)
        if redis_client is not None:
            try:
                pong = await redis_client.ping()
                services["redis"] = {"status": "up", "ping": pong}
            except Exception as exc:  # noqa: BLE001
                logger.exception("Redis health check failed: %s", exc)
                services["redis"] = {"status": "error", "detail": str(exc)}
        else:
            services["redis"] = {"status": "not_connected"}

        return HealthResponse(
            message_key=MessageKey.HEALTH_UP.value,
            status="ok",
            services=services,
        )

    return router
