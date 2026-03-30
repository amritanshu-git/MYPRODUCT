"""HTTP header names used by the API (avoid typos and hardcoded literals)."""

from enum import Enum


class HttpHeaderName(str, Enum):
    """Standard and application-specific header identifiers."""

    AUTHORIZATION = "Authorization"
    CONTENT_TYPE = "Content-Type"
    ACCEPT = "Accept"
