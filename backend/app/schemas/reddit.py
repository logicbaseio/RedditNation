"""Reddit account API schemas."""

from datetime import datetime

from pydantic import BaseModel


class RedditAccountResponse(BaseModel):
    """Connected Reddit account (no tokens)."""

    id: int
    reddit_username: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class RedditConnectUrlResponse(BaseModel):
    """URL to redirect user to for Reddit OAuth."""

    authorize_url: str
