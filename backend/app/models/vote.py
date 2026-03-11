import enum

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class VoteType(str, enum.Enum):
    UPVOTE = "upvote"
    SAVE = "save"
    TRY_LATER = "try_later"


class Vote(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "votes"
    __table_args__ = (
        UniqueConstraint("user_id", "place_id", "vote_type", name="uq_user_place_vote"),
    )

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=False, index=True
    )
    place_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("places.id"), nullable=False, index=True
    )
    vote_type: Mapped[str] = mapped_column(String(20), nullable=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="votes")
    place: Mapped["Place"] = relationship("Place", back_populates="votes")
