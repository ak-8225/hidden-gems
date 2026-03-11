from typing import Optional

from sqlalchemy import Float, String, Text, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class Review(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "reviews"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=False, index=True
    )
    place_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("places.id"), nullable=False, index=True
    )

    rating: Mapped[float] = mapped_column(Float, nullable=False)  # 1.0 - 5.0
    review_text: Mapped[Optional[str]] = mapped_column(Text)

    # AI-computed fields
    sentiment_score: Mapped[float] = mapped_column(Float, default=0.0)  # -1.0 to 1.0
    authenticity_flag: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="reviews")
    place: Mapped["Place"] = relationship("Place", back_populates="reviews")
