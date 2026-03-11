from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from app.models.place import PlaceCategory


class PlaceBase(BaseModel):
    name: str = Field(..., max_length=300)
    description: Optional[str] = None
    category: PlaceCategory
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    tags: Optional[List[str]] = []
    why_underrated: Optional[str] = None


class PlaceCreate(PlaceBase):
    photo_urls: Optional[List[str]] = []


class PlaceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[PlaceCategory] = None
    tags: Optional[List[str]] = None


class PlaceResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    category: str
    status: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    gem_score: float
    avg_rating: float
    review_count: int
    avg_sentiment: float
    photo_urls: List[str] = []
    tags: List[str] = []
    why_underrated: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class PlaceFeedResponse(BaseModel):
    places: List[PlaceResponse]
    total: int
    page: int
    page_size: int


class NearbyRequest(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    radius_km: float = Field(default=10.0, ge=0.1, le=100.0)
    category: Optional[PlaceCategory] = None
    limit: int = Field(default=20, ge=1, le=100)
