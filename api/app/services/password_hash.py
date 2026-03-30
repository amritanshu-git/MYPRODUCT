"""Bcrypt password hashing shared by the API and seed scripts."""

from passlib.context import CryptContext

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:
    """Return a bcrypt hash suitable for storing in MongoDB."""
    return _pwd_context.hash(plain)


def verify_password(plain: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    return _pwd_context.verify(plain, password_hash)
