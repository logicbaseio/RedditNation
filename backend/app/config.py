"""Application configuration from environment variables."""

from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """App settings loaded from environment."""

    # App
    app_name: str = "RedditNation"
    debug: bool = Field(default=False, alias="DEBUG")

    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/redditnation",
        alias="DATABASE_URL",
    )
    database_url_sync: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/redditnation",
        alias="DATABASE_URL_SYNC",
    )

    # Redis (for Celery)
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")

    # JWT
    secret_key: str = Field(default="change-me-in-production", alias="SECRET_KEY")
    algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(
        default=60 * 24 * 7, alias="ACCESS_TOKEN_EXPIRE_MINUTES"
    )

    # Reddit API (app-level credentials)
    reddit_client_id: str = Field(default="", alias="REDDIT_CLIENT_ID")
    reddit_client_secret: str = Field(default="", alias="REDDIT_CLIENT_SECRET")
    reddit_user_agent: str = Field(
        default="RedditNation:lead-scout:v0.1 (by /u/YourRedditUsername)",
        alias="REDDIT_USER_AGENT",
    )
    # Reddit OAuth (must match redirect URI in Reddit app settings)
    reddit_redirect_uri: str = Field(
        default="http://localhost:8000/api/v1/reddit/callback",
        alias="REDDIT_REDIRECT_URI",
    )
    # Where to send user after successful connect (frontend URL)
    frontend_redirect_uri: str = Field(
        default="http://localhost:5173/settings",
        alias="FRONTEND_REDIRECT_URI",
    )

    # Celery
    celery_broker_url: str = Field(default="redis://localhost:6379/0", alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(
        default="redis://localhost:6379/0", alias="CELERY_RESULT_BACKEND"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance."""
    return Settings()
