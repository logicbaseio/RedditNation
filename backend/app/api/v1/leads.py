"""Leads list, get, update (status/notes)."""

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import CurrentUser, DbSession
from app.models.campaign import Campaign
from app.models.lead import Lead
from app.schemas.lead import LeadResponse, LeadUpdate

router = APIRouter()


def _campaign_owned(db, campaign_id: int, user_id: int) -> Campaign | None:
    """Return campaign if it exists and belongs to user."""
    return (
        db.query(Campaign)
        .filter(Campaign.id == campaign_id, Campaign.user_id == user_id)
        .first()
    )


@router.get("", response_model=list[LeadResponse])
def list_leads(
    current_user: CurrentUser,
    db: DbSession,
    campaign_id: int | None = Query(None, description="Filter by campaign"),
    status_filter: str | None = Query(None, alias="status", description="new, contacted, ignored"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """List leads for the current user, optionally filtered by campaign and status."""
    q = db.query(Lead).join(Campaign).filter(Campaign.user_id == current_user.id)
    if campaign_id is not None:
        if not _campaign_owned(db, campaign_id, current_user.id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
        q = q.filter(Lead.campaign_id == campaign_id)
    if status_filter:
        q = q.filter(Lead.status == status_filter)
    q = q.order_by(Lead.matched_at.desc()).offset(offset).limit(limit)
    return q.all()


@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead(lead_id: int, current_user: CurrentUser, db: DbSession):
    """Get a lead by id (must belong to user via campaign)."""
    lead = (
        db.query(Lead)
        .join(Campaign)
        .filter(Lead.id == lead_id, Campaign.user_id == current_user.id)
        .first()
    )
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    return lead


@router.patch("/{lead_id}", response_model=LeadResponse)
def update_lead(lead_id: int, payload: LeadUpdate, current_user: CurrentUser, db: DbSession):
    """Update lead status and/or notes."""
    lead = (
        db.query(Lead)
        .join(Campaign)
        .filter(Lead.id == lead_id, Campaign.user_id == current_user.id)
        .first()
    )
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    if payload.status is not None:
        lead.status = payload.status
    if payload.notes is not None:
        lead.notes = payload.notes
    db.commit()
    db.refresh(lead)
    return lead
