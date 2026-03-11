import enum

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class SubmissionStatus(str, enum.Enum):
    PENDING = "pending"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"


class Submission(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "submissions"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=False, index=True
    )
    place_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("places.id"), nullable=False, unique=True
    )
    status: Mapped[str] = mapped_column(
        String(20), default=SubmissionStatus.PENDING.value, index=True
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="submissions")
    place: Mapped["Place"] = relationship("Place", back_populates="submission")
