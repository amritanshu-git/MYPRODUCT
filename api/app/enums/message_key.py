"""Stable keys for API response messages (i18n / client mapping friendly)."""

from enum import Enum


class MessageKey(str, Enum):
    """Machine-readable message identifiers returned in JSON bodies."""

    OK = "ok"
    HEALTH_UP = "health.up"
    SECURE_DOC_OK = "secure.documentation.ok"
    INVALID_TOKEN = "auth.invalid_token"
    MISSING_TOKEN = "auth.missing_token"
    DEV_TOKEN_ISSUED = "auth.dev_token_issued"
    LOGIN_OK = "auth.login_ok"
    LOGIN_FAILED = "auth.login_failed"
    AUTH_MONGO_REQUIRED = "auth.mongo_required"
    LOG_INGEST_OK = "logs.ui.ingest_ok"
