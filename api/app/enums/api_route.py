"""URL path segments for versioned REST routes (single source of truth)."""

from enum import Enum


class ApiRouteSegment(str, Enum):
    """Route segments under the configured API prefix."""

    HEALTH = "health"
    SECURE_DOCUMENTATION = "secure/documentation"
    AUTH_TOKEN = "auth/token"
    AUTH_LOGIN = "auth/login"
    LOGS_UI = "logs/ui"
