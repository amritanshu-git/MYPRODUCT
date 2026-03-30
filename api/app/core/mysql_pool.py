"""MySQL connection pool (optional when credentials are not yet configured)."""

import logging
from typing import Any, Optional

import pymysql
from dbutils.pooled_db import PooledDB

from app.config.settings import Settings
from app.enums.log_event import LogEventType

logger = logging.getLogger(__name__)


def _ensure_mysql_database_exists(settings: Settings) -> None:
    """
    Create the configured database if it is missing (avoids 1049 Unknown database on pool init).
    Connects without selecting a schema, then CREATE DATABASE IF NOT EXISTS.
    """
    name = settings.mysql_database.strip()
    if not name:
        return
    ident = name.replace("`", "``")
    conn = pymysql.connect(
        host=settings.mysql_host,
        port=settings.mysql_port,
        user=settings.mysql_user,
        password=settings.mysql_password,
        charset="utf8mb4",
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{ident}` "
                "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        logger.info(
            "[%s] MySQL database ready name=%s",
            LogEventType.DATABASE.value,
            name,
        )
    finally:
        conn.close()


def create_mysql_pool(settings: Settings) -> Optional[PooledDB]:
    """
    Build a DBUtils pooled connection factory for MySQL when configuration is complete.
    Returns None if MySQL is not configured (user fills .env later).
    """
    if not settings.mysql_configured:
        logger.info(
            "[%s] MySQL skipped (MYSQL_USER / MYSQL_DATABASE not set)",
            LogEventType.DATABASE.value,
        )
        return None

    try:
        _ensure_mysql_database_exists(settings)
    except Exception as exc:  # noqa: BLE001
        logger.exception(
            "[%s] MySQL ensure database failed (create DB manually or fix credentials): %s",
            LogEventType.DATABASE.value,
            exc,
        )
        raise

    pool = PooledDB(
        pymysql,
        mincached=settings.mysql_pool_min_size,
        maxcached=settings.mysql_pool_max_size,
        maxconnections=settings.mysql_pool_max_size,
        blocking=True,
        host=settings.mysql_host,
        port=settings.mysql_port,
        user=settings.mysql_user,
        password=settings.mysql_password,
        database=settings.mysql_database,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )
    logger.info("[%s] MySQL pool ready", LogEventType.DATABASE.value)
    return pool


def ping_mysql_pool(pool: PooledDB) -> dict[str, Any]:
    """
    Run a lightweight SELECT 1 against the pool to verify connectivity.
    Used by the health endpoint when MySQL is enabled.
    """
    conn = pool.connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1 AS ok")
            row = cursor.fetchone()
        return {"mysql": "up", "result": row}
    finally:
        conn.close()
