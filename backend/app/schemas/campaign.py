"""Campaign CRUD schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class CampaignCreate(BaseModel):
    """Payload for creating a campaign."""

    name: str = Field(..., min_length=1, max_length=255)
    product_description: str = Field(..., min_length=1)
    target_audience: str = Field(..., min_length=1)
    niche: str | None = None
    subreddits: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    negative_keywords: list[str] = Field(default_factory=list)
    auto_reply_enabled: bool = False
    auto_dm_enabled: bool = False
    reply_template: str | None = None
    dm_template: str | None = None
    outreach_rate_limit_per_hour: int = Field(default=10, ge=1, le=60)


class CampaignUpdate(BaseModel):
    """Payload for partial campaign update."""

    name: str | None = Field(None, min_length=1, max_length=255)
    product_description: str | None = None
    target_audience: str | None = None
    niche: str | None = None
    subreddits: list[str] | None = None
    keywords: list[str] | None = None
    negative_keywords: list[str] | None = None
    is_active: bool | None = None
    auto_reply_enabled: bool | None = None
    auto_dm_enabled: bool | None = None
    reply_template: str | None = None
    dm_template: str | None = None
    outreach_rate_limit_per_hour: int | None = Field(None, ge=1, le=60)


class CampaignResponse(BaseModel):
    """Campaign in API responses."""

    id: int
    user_id: int
    name: str
    product_description: str
    target_audience: str
    niche: str | None
    subreddits: list
    keywords: list
    negative_keywords: list
    is_active: bool
    auto_reply_enabled: bool
    auto_dm_enabled: bool
    reply_template: str | None
    dm_template: str | None
    outreach_rate_limit_per_hour: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
