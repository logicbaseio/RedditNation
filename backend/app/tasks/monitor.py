"""
24/7 Reddit monitor: poll subreddits for active campaigns and create leads.
Run on a schedule via Celery Beat (e.g. every 1–2 minutes).
"""

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.tasks.celery_app import celery_app
from app.core.reddit_client import create_praw_reddit
from app.services.lead_service import process_item_against_campaign
from app.models.campaign import Campaign

# Bounded fetch size per subreddit per cycle to stay within rate limits
SUBMISSIONS_LIMIT = 25
COMMENTS_LIMIT = 50


def get_active_campaigns(db: Session) -> list[Campaign]:
    """Return campaigns that are active; caller skips those with no subreddits."""
    campaigns = db.query(Campaign).filter(Campaign.is_active.is_(True)).all()
    return [c for c in campaigns if (c.subreddits or [])]


@celery_app.task(name="app.tasks.monitor.run_monitor_cycle")
def run_monitor_cycle():
    """
    One cycle: for each active campaign, fetch recent submissions and comments
    from its subreddits, match against keywords, and create leads.
    Uses bounded polling so the task completes; schedule with Celery Beat every 1–2 min.
    """
    db = SessionLocal()
    try:
        campaigns = get_active_campaigns(db)
        if not campaigns:
            return {"campaigns": 0, "leads_created": 0}

        reddit = create_praw_reddit()
        leads_created = 0

        for campaign in campaigns:
            for sub_name in (campaign.subreddits or [])[:50]:
                if not sub_name or not str(sub_name).strip():
                    continue
                sub_name = str(sub_name).strip().lower()
                try:
                    sub = reddit.subreddit(sub_name)
                    for item in sub.new(limit=SUBMISSIONS_LIMIT):
                        lead = process_item_against_campaign(db, campaign, item)
                        if lead:
                            leads_created += 1
                except Exception:
                    pass
                try:
                    sub = reddit.subreddit(sub_name)
                    for item in sub.comments(limit=COMMENTS_LIMIT):
                        lead = process_item_against_campaign(db, campaign, item)
                        if lead:
                            leads_created += 1
                except Exception:
                    pass

        return {"campaigns": len(campaigns), "leads_created": leads_created}
    finally:
        db.close()
