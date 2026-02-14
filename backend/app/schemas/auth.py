"""Auth-related Pydantic schemas."""

from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    """Payload for user registration."""

    email: EmailStr
    password: str
    full_name: str | None = None


class UserLogin(BaseModel):
    """Payload for login."""

    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User in API responses (no password)."""

    id: int
    email: str
    full_name: str | None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    """JWT access token response."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class TokenData(BaseModel):
    """Data encoded in JWT."""

    sub: str  # user id
    exp: datetime
    email: str | None = None
