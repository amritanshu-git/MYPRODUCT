"""Deployment / runtime environment labels."""

from enum import Enum


class AppEnvironment(str, Enum):
    """Supported application environments (aligned with APP_ENV)."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TEST = "test"
