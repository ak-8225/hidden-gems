"""Recommendation endpoints."""

import numpy as np
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_user
from app.db.session import get_db
from app.models import Place, PlaceStatus, Review, User, Vote, VoteType
from app.api.v1.endpoints.places import place_to_response
from app.schemas.place import PlaceResponse
from app.services.ai.recommendation import (
    PlaceEmbeddingInput,
    content_based_recommendations,
    generate_place_embedding,
    generate_user_profile_embedding,
)

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/for-me", response_model=list[PlaceResponse])
async def get_recommendations(
    limit: int = 20,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get personalized recommendations based on content similarity."""
    # Get places user rated >= 3.5 or upvoted/saved
    liked_reviews = await db.execute(
        select(Review.place_id).where(Review.user_id == user.id, Review.rating >= 3.5)
    )
    liked_votes = await db.execute(
        select(Vote.place_id).where(
            Vote.user_id == user.id,
            Vote.vote_type.in_([VoteType.UPVOTE.value, VoteType.SAVE.value]),
        )
    )

    liked_ids = set()
    liked_ids.update(r[0] for r in liked_reviews.all())
    liked_ids.update(v[0] for v in liked_votes.all())

    if not liked_ids:
        # Cold start: return top gems
        result = await db.execute(
            select(Place)
            .where(Place.status == PlaceStatus.APPROVED.value)
            .order_by(Place.gem_score.desc())
            .limit(limit)
        )
        return [place_to_response(p) for p in result.scalars().all()]

    # Get liked places for embedding
    liked_places = await db.execute(select(Place).where(Place.id.in_(liked_ids)))
    liked_places = liked_places.scalars().all()

    liked_embeddings = []
    for p in liked_places:
        emb = generate_place_embedding(
            PlaceEmbeddingInput(
                place_id=str(p.id),
                name=p.name,
                description=p.description or "",
                category=p.category,
                tags=p.tags or [],
                city=p.city,
            )
        )
        liked_embeddings.append(emb)

    user_profile = generate_user_profile_embedding(liked_embeddings)

    # Get candidate places
    candidates = await db.execute(
        select(Place).where(
            Place.status == PlaceStatus.APPROVED.value,
            Place.id.notin_(liked_ids),
        )
    )
    candidates = candidates.scalars().all()

    if not candidates:
        return []

    candidate_embeddings = []
    candidate_ids = []
    for p in candidates:
        emb = generate_place_embedding(
            PlaceEmbeddingInput(
                place_id=str(p.id),
                name=p.name,
                description=p.description or "",
                category=p.category,
                tags=p.tags or [],
                city=p.city,
            )
        )
        candidate_embeddings.append(emb)
        candidate_ids.append(p.id)

    ranked = content_based_recommendations(
        user_embedding=user_profile,
        candidate_embeddings=np.array(candidate_embeddings),
        candidate_ids=candidate_ids,
        top_k=limit,
    )

    ranked_ids = [pid for pid, _ in ranked]
    if not ranked_ids:
        return []

    result = await db.execute(select(Place).where(Place.id.in_(ranked_ids)))
    places_map = {p.id: p for p in result.scalars().all()}
    return [place_to_response(places_map[rid]) for rid in ranked_ids if rid in places_map]
