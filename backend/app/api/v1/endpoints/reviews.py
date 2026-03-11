"""Review and voting endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user
from app.db.session import get_db
from app.models import Place, Review, User, Vote, VoteType
from app.schemas.review import ReviewCreate, ReviewResponse, VoteCreate
from app.services.ai.sentiment import analyze_sentiment
from app.services.ai.gem_scorer import compute_gem_score, GemScoreInput

router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.post("/", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
async def create_review(
    body: ReviewCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a review and trigger gem score recalculation."""
    place = (await db.execute(select(Place).where(Place.id == body.place_id))).scalar_one_or_none()
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")

    existing = await db.execute(
        select(Review).where(Review.user_id == user.id, Review.place_id == body.place_id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="You already reviewed this place")

    # Analyze sentiment
    sentiment = analyze_sentiment(body.review_text) if body.review_text else 0.0

    review = Review(
        user_id=user.id,
        place_id=body.place_id,
        rating=body.rating,
        review_text=body.review_text,
        sentiment_score=sentiment,
    )
    db.add(review)
    await db.flush()

    # Recalculate place aggregates
    agg = await db.execute(
        select(
            func.avg(Review.rating),
            func.count(Review.id),
            func.avg(Review.sentiment_score),
        ).where(Review.place_id == body.place_id)
    )
    avg_rating, review_count, avg_sentiment = agg.one()

    place.avg_rating = float(avg_rating or 0)
    place.review_count = int(review_count or 0)
    place.avg_sentiment = float(avg_sentiment or 0)

    # Recalculate gem score
    vote_counts = await db.execute(
        select(Vote.vote_type, func.count(Vote.id))
        .where(Vote.place_id == body.place_id)
        .group_by(Vote.vote_type)
    )
    vote_map = {vt: cnt for vt, cnt in vote_counts.all()}

    auth_count = await db.execute(
        select(func.count(Review.id)).where(
            Review.place_id == body.place_id, Review.authenticity_flag == True
        )
    )
    authentic = auth_count.scalar() or 0

    gem_input = GemScoreInput(
        avg_rating=place.avg_rating,
        review_count=place.review_count,
        avg_sentiment=place.avg_sentiment,
        authenticity_ratio=authentic / max(place.review_count, 1),
        upvote_count=vote_map.get(VoteType.UPVOTE.value, 0),
        save_count=vote_map.get(VoteType.SAVE.value, 0),
        submitter_trust_score=0.5,
    )
    score = compute_gem_score(gem_input)
    place.gem_score = score.total

    await db.commit()
    await db.refresh(review)
    return review


@router.get("/place/{place_id}", response_model=list[ReviewResponse])
async def get_place_reviews(
    place_id: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(Review)
        .where(Review.place_id == place_id)
        .order_by(Review.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/vote", status_code=status.HTTP_201_CREATED)
async def vote_on_place(
    body: VoteCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upvote, save, or mark a place as 'try later'."""
    # Validate vote type
    try:
        VoteType(body.vote_type)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid vote type")

    existing = await db.execute(
        select(Vote).where(
            Vote.user_id == user.id,
            Vote.place_id == body.place_id,
            Vote.vote_type == body.vote_type,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Already voted")

    vote = Vote(user_id=user.id, place_id=body.place_id, vote_type=body.vote_type)
    db.add(vote)
    await db.commit()
    return {"status": "ok"}
