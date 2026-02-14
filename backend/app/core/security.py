"""JWT and password hashing."""

from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import get_settings

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check plain password against hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


def create_access_token(subject: str | int, email: str | None = None) -> str:
    """Create JWT access token. Subject is typically user id."""
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    to_encode: dict[str, Any] = {
        "sub": str(subject),
        "exp": expire,
        "email": email,
    }
    return jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm,
    )


def decode_access_token(token: str) -> dict[str, Any] | None:
    """Decode and validate JWT; return payload or None."""
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
        return payload
    except JWTError:
        return None


def create_reddit_oauth_state(user_id: int) -> str:
    """Create a short-lived JWT for Reddit OAuth state (CSRF)."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=10)
    to_encode: dict[str, Any] = {
        "sub": str(user_id),
        "exp": expire,
        "purpose": "reddit_connect",
    }
    return jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.algorithm,
    )


def decode_reddit_oauth_state(state: str) -> int | None:
    """Verify state JWT and return user_id, or None if invalid."""
    try:
        payload = jwt.decode(
            state,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
        if payload.get("purpose") != "reddit_connect" or "sub" not in payload:
            return None
        return int(payload["sub"])
    except (JWTError, ValueError):
        return None
