"""Create leads and perform outreach (reply/DM)."""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.reddit_client import (
    create_praw_reddit,
    get_author_name,
    get_body,
    get_permalink,
    get_reddit_id,
    get_subreddit_name,
    reply_to_item,
    send_dm,
)
from app.models.campaign import Campaign
from app.models.lead import Lead
from app.models.outreach_log import OutreachLog
from app.models.reddit_account import RedditAccount
from app.services.matching_service import MatchingService
from praw.models import Comment, Submission


def utc_from_timestamp(ts: float | None) -> datetime | None:
    """Convert Reddit created_utc to timezone-aware datetime."""
    if ts is None:
        return None
    return datetime.fromtimestamp(ts, tz=timezone.utc)


def create_lead_from_item(
    db: Session,
    campaign: Campaign,
    item: Comment | Submission,
    match_reason: str | None,
) -> Lead | None:
    """
    If a lead with this reddit_id doesn't exist, create one and return it.
    Otherwise return None (idempotent).
    """
    reddit_id = get_reddit_id(item)
    existing = db.query(Lead).filter(Lead.reddit_id == reddit_id).first()
    if existing:
        return None
    source = "post" if isinstance(item, Submission) else "comment"
    created_utc = utc_from_timestamp(getattr(item, "created_utc", None))
    lead = Lead(
        campaign_id=campaign.id,
        reddit_username=get_author_name(item),
        post_url=get_permalink(item),
        reference_text=get_body(item)[:10000],  # cap length
        source=source,
        subreddit=get_subreddit_name(item),
        reddit_id=reddit_id,
        created_utc=created_utc,
        match_reason=match_reason,
        status="new",
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


def process_item_against_campaign(
    db: Session,
    campaign: Campaign,
    item: Comment | Submission,
) -> Lead | None:
    """
    Run matching for one Reddit item; create lead if it matches. Returns new Lead or None.
    """
    text = get_body(item)
    should_create, match_reason = MatchingService.should_create_lead(
        text,
        campaign.keywords or [],
        campaign.negative_keywords or [],
    )
    if not should_create:
        return None
    return create_lead_from_item(db, campaign, item, match_reason)


def _render_template(template: str | None, username: str, reference_snippet: str) -> str:
    """Replace placeholders in template."""
    if not template:
        return ""
    return (
        template.replace("{username}", username)
        .replace("{reference_snippet}", reference_snippet[:200])
    )


def send_reply_for_lead(
    db: Session,
    lead: Lead,
    reddit_account: RedditAccount,
    body: str,
) -> bool:
    """
    Reply to the lead's post/comment using the given Reddit account.
    Logs to OutreachLog. Returns True if reply succeeded.
    """
    if not reddit_account.refresh_token:
        log = OutreachLog(
            lead_id=lead.id,
            action_type="reply",
            body_sent=body,
            success=False,
            error_message="No Reddit refresh token",
        )
        db.add(log)
        db.commit()
        return False
    reddit = create_praw_reddit(refresh_token=reddit_account.refresh_token)
    ok = False
    error_msg = None
    try:
        if lead.source == "comment":
            short_id = lead.reddit_id.replace("t1_", "")
            item = reddit.comment(id=short_id)
        else:
            short_id = lead.reddit_id.replace("t3_", "")
            item = reddit.submission(id=short_id)
        ok = reply_to_item(reddit, item, body)
    except Exception as e:
        error_msg = str(e)
    log = OutreachLog(
        lead_id=lead.id,
        action_type="reply",
        body_sent=body,
        success=ok,
        error_message=error_msg,
    )
    db.add(log)
    if ok:
        lead.status = "contacted"
    db.commit()
    return ok


def send_dm_for_lead(
    db: Session,
    lead: Lead,
    reddit_account: RedditAccount,
    subject: str,
    body: str,
) -> bool:
    """Send DM to lead's Reddit username. Logs to OutreachLog. Returns True on success."""
    if not reddit_account.refresh_token:
        log = OutreachLog(
            lead_id=lead.id,
            action_type="dm",
            body_sent=body,
            success=False,
            error_message="No Reddit refresh token",
        )
        db.add(log)
        db.commit()
        return False
    reddit = create_praw_reddit(refresh_token=reddit_account.refresh_token)
    try:
        ok = send_dm(reddit, lead.reddit_username, subject=subject, body=body)
        error_msg = None
    except Exception as e:
        ok = False
        error_msg = str(e)
    log = OutreachLog(
        lead_id=lead.id,
        action_type="dm",
        body_sent=body,
        success=ok,
        error_message=error_msg,
    )
    db.add(log)
    if ok:
        lead.status = "contacted"
    db.commit()
    return ok
