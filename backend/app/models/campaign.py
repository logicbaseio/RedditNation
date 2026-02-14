"""Campaign / monitor config: product, audience, subreddits, matching rules."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.lead import Lead


class Campaign(Base):
    """Monitor configuration: what to look for and where."""

    __tablename__ = "campaigns"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    product_description: Mapped[str] = mapped_column(Text, nullable=False)
    target_audience: Mapped[str] = mapped_column(Text, nullable=False)
    niche: Mapped[str | None] = mapped_column(String(255), nullable=True)
    subreddits: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)  # ["sub1", "sub2"]
    keywords: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)  # ["phrase1", "phrase2"]
    negative_keywords: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    auto_reply_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    auto_dm_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reply_template: Mapped[str | None] = mapped_column(Text, nullable=True)
    dm_template: Mapped[str | None] = mapped_column(Text, nullable=True)
    outreach_rate_limit_per_hour: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship("User", back_populates="campaigns")
    leads: Mapped[list["Lead"]] = relationship(
        "Lead", back_populates="campaign", cascade="all, delete-orphan"
    )
