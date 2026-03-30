"""Application enumerations (centralized, no magic strings in business logic)."""

from app.enums.api_route import ApiRouteSegment
from app.enums.app_environment import AppEnvironment
from app.enums.http_header import HttpHeaderName
from app.enums.jwt_algorithm import JwtAlgorithm
from app.enums.log_event import LogEventType
from app.enums.message_key import MessageKey

__all__ = [
    "ApiRouteSegment",
    "AppEnvironment",
    "HttpHeaderName",
    "JwtAlgorithm",
    "LogEventType",
    "MessageKey",
]
