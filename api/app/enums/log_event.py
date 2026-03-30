"""Structured log event categories for filtering and auditing."""

from enum import Enum


class LogEventType(str, Enum):
    """High-level categories written to log files."""

    LIFECYCLE = "lifecycle"
    HTTP_REQUEST = "http_request"
    DATABASE = "database"
    CACHE = "cache"
    AUTH = "auth"
    UI_CLIENT = "ui_client"
