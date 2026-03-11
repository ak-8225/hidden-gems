import json
from typing import List, Optional

from sqlalchemy import Float, String, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class User(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[Optional[str]] = mapped_column(String(200))
    bio: Mapped[Optional[str]] = mapped_column(String(1000))
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500))

    # Trust & reputation
    trust_score: Mapped[float] = mapped_column(Float, default=0.5)
    total_submissions: Mapped[int] = mapped_column(Integer, default=0)
    validated_submissions: Mapped[int] = mapped_column(Integer, default=0)

    # Preferences stored as JSON string for SQLite compatibility
    _preference_tags: Mapped[Optional[str]] = mapped_column("preference_tags", Text, default="[]")

    @property
    def preference_tags(self) -> list:
        return json.loads(self._preference_tags) if self._preference_tags else []

    @preference_tags.setter
    def preference_tags(self, value: list):
        self._preference_tags = json.dumps(value)

    # Relationships
    reviews: Mapped[List["Review"]] = relationship("Review", back_populates="user")
    submissions: Mapped[List["Submission"]] = relationship("Submission", back_populates="user")
    votes: Mapped[List["Vote"]] = relationship("Vote", back_populates="user")

    @property
    def submission_accuracy(self) -> float:
        if self.total_submissions == 0:
            return 0.0
        return self.validated_submissions / self.total_submissions
