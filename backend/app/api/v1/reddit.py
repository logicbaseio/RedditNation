"""Reddit OAuth: connect account, callback, list/remove accounts."""

from urllib.parse import urlencode

from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import RedirectResponse

from app.api.deps import CurrentUser, DbSession
from app.config import get_settings
from app.core.security import create_reddit_oauth_state, decode_reddit_oauth_state
from app.models.reddit_account import RedditAccount
from app.schemas.reddit import RedditAccountResponse, RedditConnectUrlResponse
from app.services.reddit_oauth_service import (
    build_authorize_url,
    exchange_code_for_tokens,
    get_reddit_username,
)

router = APIRouter()
settings = get_settings()


@router.get("/connect", response_model=RedditConnectUrlResponse)
def get_connect_url(current_user: CurrentUser):
    """
    Return the Reddit OAuth URL. Frontend should redirect the user to this URL.
    User will log into Reddit (if needed) and grant permissions, then Reddit redirects to our callback.
    """
    state = create_reddit_oauth_state(current_user.id)
    authorize_url = build_authorize_url(settings.reddit_redirect_uri, state)
    return RedditConnectUrlResponse(authorize_url=authorize_url)


@router.get("/callback")
def oauth_callback(
    db: DbSession,
    code: str | None = Query(None),
    state: str | None = Query(None),
    error: str | None = Query(None),
):
    """
    Reddit redirects here after user authorizes (or denies).
    Exchanges code for tokens, fetches username, saves RedditAccount, then redirects to frontend.
    """
    if error:
        # User denied or Reddit returned an error
        params = urlencode({"reddit": "denied", "error": error})
        return RedirectResponse(
            url=f"{settings.frontend_redirect_uri}?{params}",
            status_code=302,
        )
    if not code or not state:
        params = urlencode({"reddit": "error", "error": "missing_code_or_state"})
        return RedirectResponse(
            url=f"{settings.frontend_redirect_uri}?{params}",
            status_code=302,
        )
    user_id = decode_reddit_oauth_state(state)
    if not user_id:
        params = urlencode({"reddit": "error", "error": "invalid_state"})
        return RedirectResponse(
            url=f"{settings.frontend_redirect_uri}?{params}",
            status_code=302,
        )
    tokens = exchange_code_for_tokens(code, settings.reddit_redirect_uri)
    if not tokens:
        params = urlencode({"reddit": "error", "error": "token_exchange_failed"})
        return RedirectResponse(
            url=f"{settings.frontend_redirect_uri}?{params}",
            status_code=302,
        )
    access_token = tokens.get("access_token")
    refresh_token = tokens.get("refresh_token")
    if not access_token:
        params = urlencode({"reddit": "error", "error": "no_access_token"})
        return RedirectResponse(
            url=f"{settings.frontend_redirect_uri}?{params}",
            status_code=302,
        )
    username = get_reddit_username(access_token)
    if not username:
        params = urlencode({"reddit": "error", "error": "could_not_get_username"})
        return RedirectResponse(
            url=f"{settings.frontend_redirect_uri}?{params}",
            status_code=302,
        )
    # Create or update RedditAccount for this user (one account per user for simplicity)
    existing = (
        db.query(RedditAccount)
        .filter(RedditAccount.user_id == user_id)
        .first()
    )
    if existing:
        existing.reddit_username = username
        existing.access_token = access_token
        existing.refresh_token = refresh_token or existing.refresh_token
        existing.is_active = True
        db.commit()
    else:
        account = RedditAccount(
            user_id=user_id,
            reddit_username=username,
            access_token=access_token,
            refresh_token=refresh_token,
            is_active=True,
        )
        db.add(account)
        db.commit()
    params = urlencode({"reddit": "connected", "username": username})
    return RedirectResponse(
        url=f"{settings.frontend_redirect_uri}?{params}",
        status_code=302,
    )


@router.get("/accounts", response_model=list[RedditAccountResponse])
def list_accounts(current_user: CurrentUser, db: DbSession):
    """List Reddit accounts connected to the current user."""
    accounts = (
        db.query(RedditAccount)
        .filter(RedditAccount.user_id == current_user.id)
        .order_by(RedditAccount.created_at.desc())
        .all()
    )
    return accounts


@router.delete("/accounts/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def disconnect_account(
    account_id: int,
    current_user: CurrentUser,
    db: DbSession,
):
    """Disconnect a Reddit account (must belong to current user)."""
    account = (
        db.query(RedditAccount)
        .filter(
            RedditAccount.id == account_id,
            RedditAccount.user_id == current_user.id,
        )
        .first()
    )
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reddit account not found",
        )
    db.delete(account)
    db.commit()
