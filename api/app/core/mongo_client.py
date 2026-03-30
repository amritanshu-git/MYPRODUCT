"""MongoDB async client (optional when MONGO_DATABASE is empty)."""

import logging
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config.settings import Settings
from app.enums.log_event import LogEventType

logger = logging.getLogger(__name__)


def create_mongo_client(settings: Settings) -> Optional[AsyncIOMotorClient]:
    """
    Instantiate a Motor client when MongoDB is configured; otherwise return None.
    """
    if not settings.mongo_configured:
        logger.info(
            "[%s] MongoDB skipped (MONGO_DATABASE not set)",
            LogEventType.DATABASE.value,
        )
        return None

    client = AsyncIOMotorClient(
        settings.mongodb_uri,
        maxPoolSize=settings.mongo_max_pool_size,
        minPoolSize=settings.mongo_min_pool_size,
    )
    logger.info("[%s] MongoDB client ready", LogEventType.DATABASE.value)
    return client


def get_mongo_database(
    client: Optional[AsyncIOMotorClient], settings: Settings
) -> Optional[AsyncIOMotorDatabase]:
    """
    Return the named database handle when client and name exist.
    """
    if client is None or not settings.mongo_database:
        return None
    return client[settings.mongo_database]
