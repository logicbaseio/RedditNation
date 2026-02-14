"""Reddit API client: PRAW wrapper. Optional direct HTTP for endpoints PRAW doesn't expose."""

from typing import Any

import praw
from praw.models import Comment, Submission

from app.config import get_settings

settings = get_settings()


def create_praw_reddit(
    *,
    username: str | None = None,
    password: str | None = None,
    refresh_token: str | None = None,
) -> praw.Reddit:
    """
    Create a PRAW Reddit instance.
    - For read-only (streaming): use client_id + client_secret only (application-only).
    - For acting as a user (reply, DM): pass username + password, or refresh_token if you have it.
    """
    creds: dict[str, Any] = {
        "client_id": settings.reddit_client_id,
        "client_secret": settings.reddit_client_secret,
        "user_agent": settings.reddit_user_agent,
    }
    if username and password:
        creds["username"] = username
        creds["password"] = password
    elif refresh_token:
        creds["refresh_token"] = refresh_token
    return praw.Reddit(**creds)


def get_subreddit_stream_submissions(reddit: praw.Reddit, subreddit_name: str):
    """Yield new submissions from a subreddit (generator)."""
    sub = reddit.subreddit(subreddit_name)
    return sub.stream.submissions(pause_after=-1)


def get_subreddit_stream_comments(reddit: praw.Reddit, subreddit_name: str):
    """Yield new comments from a subreddit (generator)."""
    sub = reddit.subreddit(subreddit_name)
    return sub.stream.comments(pause_after=-1)


def get_permalink(item: Comment | Submission) -> str:
    """Full URL to the post or comment."""
    if isinstance(item, Comment):
        return f"https://reddit.com{item.permalink}"
    return f"https://reddit.com{item.permalink}"


def get_reddit_id(item: Comment | Submission) -> str:
    """Reddit fullname (e.g. t3_xxx, t1_xxx)."""
    return item.fullname


def get_author_name(item: Comment | Submission) -> str:
    """Author username (or '[deleted]')."""
    return getattr(item.author, "name", "[deleted]") or "[deleted]"


def get_body(item: Comment | Submission) -> str:
    """Text body: selftext for submission, body for comment."""
    if isinstance(item, Submission):
        return (item.selftext or "") + " " + (item.title or "")
    return item.body or ""


def get_subreddit_name(item: Comment | Submission) -> str:
    """Subreddit display name."""
    return item.subreddit.display_name


def reply_to_item(reddit: praw.Reddit, item: Comment | Submission, text: str) -> bool:
    """Reply to a submission or comment. Returns True on success."""
    try:
        item.reply(text)
        return True
    except Exception:
        return False


def send_dm(reddit: praw.Reddit, username: str, subject: str, body: str) -> bool:
    """Send a private message to a user. Returns True on success."""
    try:
        reddit.redditor(username).message(subject=subject, body=body)
        return True
    except Exception:
        return False
