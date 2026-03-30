"""FastAPI application entry: wiring, lifespan, and versioned routers."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.auth_login import create_auth_login_router
from app.api.routes.auth_token import create_auth_token_router
from app.api.routes.health import create_health_router
from app.api.routes.secure_docs import create_secure_documentation_router
from app.api.routes.ui_log import create_ui_log_router
from app.config.settings import get_settings
from app.core.log_setup import configure_api_logging
from app.core.mongo_client import create_mongo_client
from app.core.mysql_pool import create_mysql_pool
from app.core.redis_client import create_redis_client
from app.enums.log_event import LogEventType

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Initialize shared resources (logging, pools, clients) before serving traffic.
    """
    settings = get_settings()
    configure_api_logging(settings)
    logger.info("[%s] Application starting env=%s", LogEventType.LIFECYCLE.value, settings.app_env.value)

    app.state.mysql_pool = create_mysql_pool(settings)
    app.state.mongo_client = create_mongo_client(settings)
    app.state.redis_client = await create_redis_client(settings)

    yield

    logger.info("[%s] Application shutting down", LogEventType.LIFECYCLE.value)
    mongo_client = getattr(app.state, "mongo_client", None)
    if mongo_client is not None:
        mongo_client.close()
    redis_client = getattr(app.state, "redis_client", None)
    if redis_client is not None:
        await redis_client.aclose()


def create_application() -> FastAPI:
    """
    Build the FastAPI app with CORS, API prefix, and route modules.
    """
    settings = get_settings()
    application = FastAPI(
        title=settings.api_title,
        lifespan=lifespan,
        version="0.1.0",
    )

    _cors_regex = settings.effective_cors_origin_regex()
    _cors_kw: dict = {
        "allow_origins": settings.cors_origin_list(),
        "allow_credentials": True,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }
    if _cors_regex:
        _cors_kw["allow_origin_regex"] = _cors_regex
    application.add_middleware(CORSMiddleware, **_cors_kw)

    api_prefix = settings.api_prefix
    application.include_router(create_health_router(), prefix=api_prefix)
    application.include_router(create_secure_documentation_router(), prefix=api_prefix)
    application.include_router(create_auth_login_router(), prefix=api_prefix)
    application.include_router(create_auth_token_router(), prefix=api_prefix)
    application.include_router(create_ui_log_router(), prefix=api_prefix)

    @application.get("/", tags=["root"], summary="Service index")
    async def root_index() -> dict[str, str]:
        """
        Point operators to interactive OpenAPI and the versioned health route.
        """
        return {
            "service": settings.api_title,
            "docs": "/docs",
            "openapi": "/openapi.json",
            "health": f"{api_prefix}/health",
        }

    return application


app = create_application()
