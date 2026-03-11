"""Batch Embedding Builder Pipeline.

Generates and stores embeddings for all places to enable
fast content-based recommendations.
"""

import asyncio
import json
import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.models import Place, PlaceStatus
from app.services.ai.recommendation import PlaceEmbeddingInput, generate_place_embedding
from app.core.config import get_settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def build_all_embeddings():
    settings = get_settings()
    engine = create_async_engine(settings.DATABASE_URL)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as db:
        result = await db.execute(
            select(Place).where(Place.status == PlaceStatus.APPROVED)
        )
        places = result.scalars().all()
        logger.info(f"Building embeddings for {len(places)} places")

        for i, place in enumerate(places):
            inp = PlaceEmbeddingInput(
                place_id=str(place.id),
                name=place.name,
                description=place.description or "",
                category=place.category.value,
                tags=place.tags or [],
                city=place.city,
            )
            embedding = generate_place_embedding(inp)
            place.embedding = {"v": embedding.tolist()}

            if (i + 1) % 100 == 0:
                logger.info(f"Processed {i + 1}/{len(places)}")
                await db.commit()

        await db.commit()
        logger.info("Embedding build complete")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(build_all_embeddings())
