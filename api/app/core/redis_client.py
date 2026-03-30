"""Redis async client helper."""

import logging
from typing import Optional

import redis.asyncio as redis

from app.config.settings import Settings
from app.enums.log_event import LogEventType

logger = logging.getLogger(__name__)


async def create_redis_client(settings: Settings) -> Optional[redis.Redis]:
    """
    Open an asyncio Redis connection; returns None if disabled or unreachable.
    The API continues to run without Redis (cache features stay degraded).
    """
    if not settings.redis_enabled:
        logger.debug(
            "[%s] Redis not used (set REDIS_ENABLED=true when a server is available)",
            LogEventType.CACHE.value,
        )
        return None

    client = redis.Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        db=settings.redis_db,
        decode_responses=True,
    )
    try:
        await client.ping()
        logger.info("[%s] Redis connected", LogEventType.CACHE.value)
        return client
    except (redis.ConnectionError, redis.RedisError, OSError) as exc:
        logger.warning(
            "[%s] Redis enabled but not reachable at %s:%s (%s); continuing without cache",
            LogEventType.CACHE.value,
            settings.redis_host,
            settings.redis_port,
            type(exc).__name__,
        )
        await client.aclose()
        return None
