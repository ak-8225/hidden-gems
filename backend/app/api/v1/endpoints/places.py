"""Place discovery and management endpoints."""

import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user
from app.db.session import get_db
from app.models import Place, PlaceCategory, PlaceStatus, User, Submission, SubmissionStatus
from app.schemas.place import (
    PlaceCreate,
    PlaceResponse,
    PlaceFeedResponse,
    NearbyRequest,
)

router = APIRouter(prefix="/places", tags=["places"])


def place_to_response(p: Place) -> PlaceResponse:
    return PlaceResponse(
        id=p.id,
        name=p.name,
        description=p.description,
        category=p.category,
        status=p.status,
        address=p.address,
        city=p.city,
        state=p.state,
        country=p.country,
        latitude=p.latitude,
        longitude=p.longitude,
        gem_score=p.gem_score,
        avg_rating=p.avg_rating,
        review_count=p.review_count,
        avg_sentiment=p.avg_sentiment,
        photo_urls=p.photo_urls,
        tags=p.tags,
        why_underrated=p.why_underrated,
        created_at=p.created_at,
    )


@router.get("/feed", response_model=PlaceFeedResponse)
async def discovery_feed(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    category: Optional[str] = None,
    city: Optional[str] = None,
    min_gem_score: float = Query(default=0.0, ge=0.0, le=1.0),
    db: AsyncSession = Depends(get_db),
):
    """Get the discovery feed of hidden gems, sorted by gem_score descending."""
    query = select(Place).where(Place.status == PlaceStatus.APPROVED.value)

    if category:
        query = query.where(Place.category == category)
    if city:
        query = query.where(Place.city.ilike(f"%{city}%"))
    if min_gem_score > 0:
        query = query.where(Place.gem_score >= min_gem_score)

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # Paginate, sorted by gem_score
    query = query.order_by(Place.gem_score.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    places = result.scalars().all()

    return PlaceFeedResponse(
        places=[place_to_response(p) for p in places],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{place_id}", response_model=PlaceResponse)
async def get_place(place_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Place).where(Place.id == place_id))
    place = result.scalar_one_or_none()
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    return place_to_response(place)


@router.post("/submit", response_model=PlaceResponse, status_code=status.HTTP_201_CREATED)
async def submit_place(
    body: PlaceCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit a new hidden gem for community review."""
    place = Place(
        name=body.name,
        description=body.description,
        category=body.category.value,
        address=body.address,
        city=body.city,
        state=body.state,
        country=body.country,
        postal_code=body.postal_code,
        latitude=body.latitude,
        longitude=body.longitude,
        _tags=json.dumps(body.tags or []),
        _photo_urls=json.dumps(body.photo_urls or []),
        why_underrated=body.why_underrated,
        status=PlaceStatus.PENDING.value,
    )
    db.add(place)
    await db.flush()

    submission = Submission(
        user_id=user.id,
        place_id=place.id,
        status=SubmissionStatus.PENDING.value,
    )
    db.add(submission)

    user.total_submissions += 1
    await db.commit()
    await db.refresh(place)
    return place_to_response(place)


@router.post("/nearby", response_model=list[PlaceResponse])
async def nearby_places(
    body: NearbyRequest,
    db: AsyncSession = Depends(get_db),
):
    """Find hidden gems near a geographic point."""
    lat_range = body.radius_km / 111.0
    lon_range = body.radius_km / (111.0 * max(0.01, abs(float(body.latitude))))

    query = select(Place).where(
        and_(
            Place.status == PlaceStatus.APPROVED.value,
            Place.latitude.between(body.latitude - lat_range, body.latitude + lat_range),
            Place.longitude.between(body.longitude - lon_range, body.longitude + lon_range),
        )
    )

    if body.category:
        query = query.where(Place.category == body.category.value)

    query = query.order_by(Place.gem_score.desc()).limit(body.limit)

    result = await db.execute(query)
    return [place_to_response(p) for p in result.scalars().all()]
