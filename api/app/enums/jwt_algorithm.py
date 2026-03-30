"""JWT signing algorithms supported by the API."""

from enum import Enum


class JwtAlgorithm(str, Enum):
    """Algorithms allowed for access tokens (configured via settings, not literals)."""

    HS256 = "HS256"
