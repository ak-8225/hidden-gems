import json
import enum
from typing import List, Optional

from sqlalchemy import Float, String, Integer, Text, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class PlaceCategory(str, enum.Enum):
    RESTAURANT = "restaurant"
    CAFE = "cafe"
    BAR = "bar"
    TRAVEL_SPOT = "travel_spot"
    EXPERIENCE = "experience"
    SHOP = "shop"
    ART_GALLERY = "art_gallery"
    PARK = "park"
    EVENT_VENUE = "event_venue"
    SERVICE = "service"
    OTHER = "other"


class PlaceStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    FLAGGED = "flagged"


class Place(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "places"

    name: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), default=PlaceStatus.PENDING.value, index=True)

    # Location
    address: Mapped[Optional[str]] = mapped_column(String(500))
    city: Mapped[Optional[str]] = mapped_column(String(200), index=True)
    state: Mapped[Optional[str]] = mapped_column(String(200))
    country: Mapped[Optional[str]] = mapped_column(String(200), index=True)
    postal_code: Mapped[Optional[str]] = mapped_column(String(20))
    latitude: Mapped[Optional[float]] = mapped_column(Float)
    longitude: Mapped[Optional[float]] = mapped_column(Float)

    # Media (JSON string for SQLite)
    _photo_urls: Mapped[Optional[str]] = mapped_column("photo_urls", Text, default="[]")

    # Gem scoring
    gem_score: Mapped[float] = mapped_column(Float, default=0.0, index=True)
    avg_rating: Mapped[float] = mapped_column(Float, default=0.0)
    review_count: Mapped[int] = mapped_column(Integer, default=0)
    avg_sentiment: Mapped[float] = mapped_column(Float, default=0.0)
    popularity_score: Mapped[float] = mapped_column(Float, default=0.0)
    authenticity_score: Mapped[float] = mapped_column(Float, default=0.0)

    # Tags (JSON string)
    _tags: Mapped[Optional[str]] = mapped_column("tags", Text, default="[]")

    # Embedding vector stored as JSON
    _embedding: Mapped[Optional[str]] = mapped_column("embedding", Text)

    # Why it's underrated
    why_underrated: Mapped[Optional[str]] = mapped_column(Text)

    # Relationships
    reviews: Mapped[List["Review"]] = relationship("Review", back_populates="place")
    votes: Mapped[List["Vote"]] = relationship("Vote", back_populates="place")
    submission: Mapped[Optional["Submission"]] = relationship("Submission", back_populates="place")

    @property
    def photo_urls(self) -> list:
        return json.loads(self._photo_urls) if self._photo_urls else []

    @photo_urls.setter
    def photo_urls(self, value: list):
        self._photo_urls = json.dumps(value)

    @property
    def tags(self) -> list:
        return json.loads(self._tags) if self._tags else []

    @tags.setter
    def tags(self, value: list):
        self._tags = json.dumps(value)

    @property
    def embedding(self) -> dict | None:
        return json.loads(self._embedding) if self._embedding else None

    @embedding.setter
    def embedding(self, value: dict | None):
        self._embedding = json.dumps(value) if value else None
