"""Reddit OAuth: token exchange and /api/v1/me."""

import base64
from urllib.parse import urlencode

import httpx

from app.config import get_settings

settings = get_settings()

REDDIT_AUTHORIZE_URL = "https://www.reddit.com/api/v1/authorize"
REDDIT_ACCESS_TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
REDDIT_ME_URL = "https://oauth.reddit.com/api/v1/me"

# Scopes for lead scout: identity (username), read (content), submit (reply), privatemessages (DM)
REDDIT_SCOPES = "identity read submit privatemessages"


def build_authorize_url(redirect_uri: str, state: str) -> str:
    """Build Reddit OAuth authorize URL (user will be sent here to log in and allow permissions)."""
    params = {
        "client_id": settings.reddit_client_id,
        "response_type": "code",
        "state": state,
        "redirect_uri": redirect_uri,
        "duration": "permanent",
        "scope": REDDIT_SCOPES,
    }
    return f"{REDDIT_AUTHORIZE_URL}?{urlencode(params)}"


def exchange_code_for_tokens(code: str, redirect_uri: str) -> dict | None:
    """
    Exchange authorization code for access_token and refresh_token.
    Returns dict with access_token, refresh_token, expires_in, or None on failure.
    """
    basic = base64.b64encode(
        f"{settings.reddit_client_id}:{settings.reddit_client_secret}".encode()
    ).decode()
    headers = {
        "Authorization": f"Basic {basic}",
        "User-Agent": settings.reddit_user_agent,
        "Content-Type": "application/x-www-form-urlencoded",
    }
    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_uri,
    }
    try:
        with httpx.Client() as client:
            resp = client.post(
                REDDIT_ACCESS_TOKEN_URL,
                headers=headers,
                data=data,
                timeout=15.0,
            )
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


def get_reddit_username(access_token: str) -> str | None:
    """Call Reddit /api/v1/me to get the authenticated user's username."""
    headers = {
        "Authorization": f"bearer {access_token}",
        "User-Agent": settings.reddit_user_agent,
    }
    try:
        with httpx.Client() as client:
            resp = client.get(REDDIT_ME_URL, headers=headers, timeout=10.0)
        resp.raise_for_status()
        data = resp.json()
        return data.get("name")
    except Exception:
        return None
