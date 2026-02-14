"""Lead CRUD schemas."""

from datetime import datetime

from pydantic import BaseModel


class LeadCreate(BaseModel):
    """Internal use: creating a lead from monitor (not exposed in API)."""

    campaign_id: int
    reddit_username: str
    post_url: str
    reference_text: str
    source: str  # "post" | "comment"
    subreddit: str
    reddit_id: str
    created_utc: datetime | None
    match_reason: str | None


class LeadUpdate(BaseModel):
    """Payload for updating lead (status, notes)."""

    status: str | None = None  # new, contacted, ignored
    notes: str | None = None


class LeadResponse(BaseModel):
    """Lead in API responses."""

    id: int
    campaign_id: int
    reddit_username: str
    post_url: str
    reference_text: str
    source: str
    subreddit: str
    reddit_id: str
    created_utc: datetime | None
    match_reason: str | None
    status: str
    notes: str | None
    matched_at: datetime

    model_config = {"from_attributes": True}
