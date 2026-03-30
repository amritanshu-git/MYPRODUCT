"""
Upsert demo users into MongoDB (same bcrypt hashes the API expects).

Run from repo: api\\scripts\\seed_users.py with cwd=api, or use insert-users.bat.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Ensure `app` is importable when executed as a script
_API_ROOT = Path(__file__).resolve().parent.parent
if str(_API_ROOT) not in sys.path:
    sys.path.insert(0, str(_API_ROOT))

from motor.motor_asyncio import AsyncIOMotorClient

from app.config.settings import get_settings
from app.services.mongo_collections import USERS
from app.services.password_hash import hash_password


DEMO_USERS: list[dict[str, str]] = [
    {
        "email": "user@user.com",
        "password_plain": "userpwd",
        "role": "user",
    },
    {
        "email": "admin@admin.com",
        "password_plain": "adminpwd",
        "role": "admin",
    },
]


async def main() -> None:
    settings = get_settings()
    if not settings.mongo_configured:
        print(
            "MONGO_DATABASE is not set. Add it to .env at the project root and retry.",
            file=sys.stderr,
        )
        sys.exit(1)

    client = AsyncIOMotorClient(
        settings.mongodb_uri,
        maxPoolSize=settings.mongo_max_pool_size,
        minPoolSize=settings.mongo_min_pool_size,
    )
    try:
        db = client[settings.mongo_database]
        await db[USERS].create_index("email", unique=True)

        for row in DEMO_USERS:
            email = row["email"].strip().lower()
            doc = {
                "email": email,
                "password_hash": hash_password(row["password_plain"]),
                "role": row["role"],
            }
            await db[USERS].update_one(
                {"email": email},
                {"$set": doc},
                upsert=True,
            )
            print(f"Upserted user: {email} (role={row['role']})")

        print("Done. You can log in via POST /api/v1/auth/login.")
    finally:
        client.close()


if __name__ == "__main__":
    asyncio.run(main())
