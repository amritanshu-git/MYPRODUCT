"""JWT validation dependency for protected routes."""

import logging
from typing import Annotated, Any, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.config.settings import Settings, get_settings
from app.enums.message_key import MessageKey

logger = logging.getLogger(__name__)

_bearer = HTTPBearer(auto_error=False)


def _decode_access_token(token: str, settings: Settings) -> dict[str, Any]:
    """
    Decode and validate a JWT using the configured secret and algorithm.
    Raises HTTPException on failure.
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
        return payload
    except JWTError as exc:
        logger.warning("JWT decode failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "message_key": MessageKey.INVALID_TOKEN.value,
                "detail": "Invalid or expired token",
            },
        ) from exc


async def require_jwt_payload(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    """
    FastAPI dependency that returns JWT claims when Authorization: Bearer is valid.
    """
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "message_key": MessageKey.MISSING_TOKEN.value,
                "detail": "Bearer token required",
            },
        )
    return _decode_access_token(credentials.credentials, settings)


JwtPayload = Annotated[dict[str, Any], Depends(require_jwt_payload)]
