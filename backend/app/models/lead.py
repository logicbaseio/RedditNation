"""Lead: a Reddit user/post/comment that matched campaign criteria."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.campaign import Campaign
    from app.models.outreach_log import OutreachLog


class Lead(Base):
    """A matched Reddit user (post or comment) as a lead."""

    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False
    )
    reddit_username: Mapped[str] = mapped_column(String(255), nullable=False)
    post_url: Mapped[str] = mapped_column(Text, nullable=False)
    reference_text: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(20), nullable=False)  # "post" | "comment"
    subreddit: Mapped[str] = mapped_column(String(255), nullable=False)
    reddit_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)  # fullname e.g. t3_xxx
    created_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    match_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="new", nullable=False)  # new, contacted, ignored
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    matched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    campaign: Mapped["Campaign"] = relationship("Campaign", back_populates="leads")
    outreach_logs: Mapped[list["OutreachLog"]] = relationship(
        "OutreachLog", back_populates="lead", cascade="all, delete-orphan"
    )
