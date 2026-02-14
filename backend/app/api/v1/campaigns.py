"""Campaigns CRUD and list."""

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser, DbSession
from app.models.campaign import Campaign
from app.schemas.campaign import CampaignCreate, CampaignResponse, CampaignUpdate

router = APIRouter()


@router.get("", response_model=list[CampaignResponse])
def list_campaigns(current_user: CurrentUser, db: DbSession):
    """List campaigns for the current user."""
    campaigns = (
        db.query(Campaign)
        .filter(Campaign.user_id == current_user.id)
        .order_by(Campaign.created_at.desc())
        .all()
    )
    return campaigns


@router.post("", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
def create_campaign(payload: CampaignCreate, current_user: CurrentUser, db: DbSession):
    """Create a new campaign."""
    campaign = Campaign(
        user_id=current_user.id,
        name=payload.name,
        product_description=payload.product_description,
        target_audience=payload.target_audience,
        niche=payload.niche,
        subreddits=payload.subreddits,
        keywords=payload.keywords,
        negative_keywords=payload.negative_keywords,
        auto_reply_enabled=payload.auto_reply_enabled,
        auto_dm_enabled=payload.auto_dm_enabled,
        reply_template=payload.reply_template,
        dm_template=payload.dm_template,
        outreach_rate_limit_per_hour=payload.outreach_rate_limit_per_hour,
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign


@router.get("/{campaign_id}", response_model=CampaignResponse)
def get_campaign(campaign_id: int, current_user: CurrentUser, db: DbSession):
    """Get a campaign by id (must belong to current user)."""
    campaign = (
        db.query(Campaign)
        .filter(Campaign.id == campaign_id, Campaign.user_id == current_user.id)
        .first()
    )
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    return campaign


@router.patch("/{campaign_id}", response_model=CampaignResponse)
def update_campaign(
    campaign_id: int,
    payload: CampaignUpdate,
    current_user: CurrentUser,
    db: DbSession,
):
    """Update a campaign (partial)."""
    campaign = (
        db.query(Campaign)
        .filter(Campaign.id == campaign_id, Campaign.user_id == current_user.id)
        .first()
    )
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(campaign, k, v)
    db.commit()
    db.refresh(campaign)
    return campaign


@router.delete("/{campaign_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_campaign(campaign_id: int, current_user: CurrentUser, db: DbSession):
    """Delete a campaign and its leads."""
    campaign = (
        db.query(Campaign)
        .filter(Campaign.id == campaign_id, Campaign.user_id == current_user.id)
        .first()
    )
    if not campaign:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    db.delete(campaign)
    db.commit()
