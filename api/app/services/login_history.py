"""Append-only login attempts stored in MongoDB."""

from datetime import datetime, timezone
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.services.mongo_collections import LOGIN_HISTORY


async def record_login_attempt(
    db: AsyncIOMotorDatabase,
    *,
    email: str,
    success: bool,
    role: Optional[str] = None,
    client_ip: Optional[str] = None,
) -> None:
    """Insert one login_history document (success or failure)."""
    doc: dict = {
        "email": email.strip().lower(),
        "success": success,
        "at": datetime.now(timezone.utc),
    }
    if role is not None:
        doc["role"] = role
    if client_ip:
        doc["client_ip"] = client_ip
    await db[LOGIN_HISTORY].insert_one(doc)
