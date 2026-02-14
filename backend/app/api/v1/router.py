"""Aggregate v1 API routes."""

from fastapi import APIRouter

from app.api.v1 import auth, campaigns, leads, reddit

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(campaigns.router, prefix="/campaigns", tags=["campaigns"])
api_router.include_router(leads.router, prefix="/leads", tags=["leads"])
api_router.include_router(reddit.router, prefix="/reddit", tags=["reddit"])
