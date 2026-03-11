"""Batch Gem Detection Pipeline.

Runs periodically to scan all places and recompute gem scores.
Can be triggered via cron job or Celery task.
"""

import asyncio
import logging

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.models import Place, PlaceStatus, Review, Vote, VoteType, Submission
from app.models.user import User
from app.services.ai.gem_scorer import compute_gem_score, should_flag_as_gem, GemScoreInput
from app.services.ai.sentiment import analyze_batch
from app.core.config import get_settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def recompute_all_gem_scores(db: AsyncSession):
    """Recompute gem scores for all approved places."""
    result = await db.execute(
        select(Place).where(Place.status == PlaceStatus.APPROVED)
    )
    places = result.scalars().all()
    logger.info(f"Recomputing gem scores for {len(places)} places")

    updated = 0
    for place in places:
        # Get review aggregates
        agg = await db.execute(
            select(
                func.avg(Review.rating),
                func.count(Review.id),
                func.avg(Review.sentiment_score),
            ).where(Review.place_id == place.id)
        )
        avg_rating, review_count, avg_sentiment = agg.one()

        # Get vote counts
        votes = await db.execute(
            select(Vote.vote_type, func.count(Vote.id))
            .where(Vote.place_id == place.id)
            .group_by(Vote.vote_type)
        )
        vote_map = {vt: cnt for vt, cnt in votes.all()}

        # Get authenticity ratio
        auth_result = await db.execute(
            select(func.count(Review.id)).where(
                Review.place_id == place.id, Review.authenticity_flag == True
            )
        )
        authentic_count = auth_result.scalar() or 0
        total_reviews = int(review_count or 0)

        # Get submitter trust score
        sub_result = await db.execute(
            select(User.trust_score)
            .join(Submission, Submission.user_id == User.id)
            .where(Submission.place_id == place.id)
        )
        submitter_trust = sub_result.scalar() or 0.5

        gem_input = GemScoreInput(
            avg_rating=float(avg_rating or 0),
            review_count=total_reviews,
            avg_sentiment=float(avg_sentiment or 0),
            authenticity_ratio=authentic_count / max(total_reviews, 1),
            upvote_count=vote_map.get(VoteType.UPVOTE, 0),
            save_count=vote_map.get(VoteType.SAVE, 0),
            submitter_trust_score=submitter_trust,
        )

        score = compute_gem_score(gem_input)
        place.gem_score = score.total
        place.avg_rating = float(avg_rating or 0)
        place.review_count = total_reviews
        place.avg_sentiment = float(avg_sentiment or 0)
        updated += 1

    await db.commit()
    logger.info(f"Updated gem scores for {updated} places")


async def backfill_sentiment_scores(db: AsyncSession):
    """Recompute sentiment for reviews that haven't been analyzed."""
    result = await db.execute(
        select(Review).where(
            Review.review_text.isnot(None),
            Review.sentiment_score == 0.0,
        )
    )
    reviews = result.scalars().all()

    if not reviews:
        logger.info("No reviews to backfill")
        return

    texts = [r.review_text for r in reviews]
    logger.info(f"Backfilling sentiment for {len(texts)} reviews")

    scores = analyze_batch(texts)
    for review, score in zip(reviews, scores):
        review.sentiment_score = score

    await db.commit()
    logger.info("Sentiment backfill complete")


async def main():
    settings = get_settings()
    engine = create_async_engine(settings.DATABASE_URL)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as db:
        await backfill_sentiment_scores(db)
        await recompute_all_gem_scores(db)

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
