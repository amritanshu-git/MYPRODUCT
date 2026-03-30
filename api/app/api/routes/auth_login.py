"""Email/password login against MongoDB users; records each attempt in login_history."""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from jose import jwt
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel, EmailStr, Field

from app.config.settings import Settings, get_settings
from app.core.mongo_client import get_mongo_database
from app.enums.api_route import ApiRouteSegment
from app.enums.message_key import MessageKey
from app.services.login_history import record_login_attempt
from app.services.mongo_collections import USERS
from app.services.password_hash import verify_password

logger = logging.getLogger(__name__)


class LoginRequest(BaseModel):
    """Credentials for password grant."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=256)


class LoginResponse(BaseModel):
    """JWT and role after successful authentication."""

    message_key: str
    access_token: str
    token_type: str = "bearer"
    expires_in_seconds: int
    role: str


def _client_ip(request: Request) -> Optional[str]:
    if request.client is None:
        return None
    return request.client.host


def create_auth_login_router() -> APIRouter:
    """Factory for POST /auth/login."""
    router = APIRouter(tags=["auth"])

    @router.post(
        f"/{ApiRouteSegment.AUTH_LOGIN.value}",
        response_model=LoginResponse,
        summary="Login with email and password (MongoDB users)",
    )
    async def post_login(
        body: LoginRequest,
        request: Request,
        settings: Settings = Depends(get_settings),
    ) -> LoginResponse:
        """
        Validate credentials against the `users` collection and issue a JWT.
        Every attempt is appended to `login_history` in MongoDB.
        """
        mongo_client = getattr(request.app.state, "mongo_client", None)
        db: Optional[AsyncIOMotorDatabase] = get_mongo_database(
            mongo_client, settings
        )
        if db is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail={
                    "message_key": MessageKey.AUTH_MONGO_REQUIRED.value,
                    "detail": "Set MONGO_DATABASE and ensure MongoDB is reachable",
                },
            )

        email_norm = body.email.strip().lower()
        ip = _client_ip(request)

        user = await db[USERS].find_one({"email": email_norm})
        if user is None or not verify_password(body.password, user.get("password_hash", "")):
            await record_login_attempt(
                db,
                email=email_norm,
                success=False,
                client_ip=ip,
            )
            logger.warning("Login failed email=%s", email_norm)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "message_key": MessageKey.LOGIN_FAILED.value,
                    "detail": "Invalid email or password",
                },
            )

        role = str(user.get("role", "user"))
        await record_login_attempt(
            db,
            email=email_norm,
            success=True,
            role=role,
            client_ip=ip,
        )

        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.jwt_access_token_expire_minutes
        )
        to_encode: dict[str, Any] = {
            "sub": email_norm,
            "role": role,
            "exp": expire,
        }
        token = jwt.encode(
            to_encode,
            settings.jwt_secret,
            algorithm=settings.jwt_algorithm,
        )
        logger.info("Login ok email=%s role=%s", email_norm, role)
        return LoginResponse(
            message_key=MessageKey.LOGIN_OK.value,
            access_token=token,
            expires_in_seconds=settings.jwt_access_token_expire_minutes * 60,
            role=role,
        )

    return router
