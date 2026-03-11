from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    place_id: str
    rating: float = Field(..., ge=1.0, le=5.0)
    review_text: Optional[str] = None


class ReviewResponse(BaseModel):
    id: str
    user_id: str
    place_id: str
    rating: float
    review_text: Optional[str] = None
    sentiment_score: float
    created_at: datetime

    model_config = {"from_attributes": True}


class VoteCreate(BaseModel):
    place_id: str
    vote_type: str  # "upvote", "save", "try_later"
