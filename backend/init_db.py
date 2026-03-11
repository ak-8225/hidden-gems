"""Initialize the database and optionally seed with sample data."""

import asyncio
import json
import uuid

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.models.base import Base
from app.models import Place, PlaceStatus, PlaceCategory, User
from app.core.auth import hash_password
from app.core.config import get_settings


SAMPLE_PLACES = [
    {
        "name": "The Nook Cafe",
        "description": "A tiny 8-seat cafe hidden in an alley. Their lavender latte and homemade scones are incredible. No wifi, no pretense, just great coffee.",
        "category": "cafe",
        "city": "Portland",
        "state": "Oregon",
        "country": "USA",
        "latitude": 45.5231,
        "longitude": -122.6765,
        "tags": ["cozy", "specialty coffee", "pastries", "quiet"],
        "why_underrated": "No social media presence, seats only 8 people, word-of-mouth only",
        "gem_score": 0.85,
        "avg_rating": 4.7,
        "review_count": 12,
    },
    {
        "name": "Abuela's Kitchen",
        "description": "Family-run Mexican restaurant with recipes passed down 4 generations. The mole negro takes 3 days to prepare.",
        "category": "restaurant",
        "city": "San Antonio",
        "state": "Texas",
        "country": "USA",
        "latitude": 29.4241,
        "longitude": -98.4936,
        "tags": ["authentic", "family-run", "mexican", "traditional"],
        "why_underrated": "Tiny strip mall location, no delivery apps, cash only",
        "gem_score": 0.91,
        "avg_rating": 4.9,
        "review_count": 8,
    },
    {
        "name": "Moonstone Beach",
        "description": "A secluded beach with naturally polished moonstones scattered across the shore. Best visited at sunrise.",
        "category": "travel_spot",
        "city": "Cambria",
        "state": "California",
        "country": "USA",
        "latitude": 35.5671,
        "longitude": -121.0975,
        "tags": ["beach", "nature", "sunrise", "secluded", "gems"],
        "why_underrated": "Overshadowed by Big Sur, no parking signs, locals keep it quiet",
        "gem_score": 0.78,
        "avg_rating": 4.5,
        "review_count": 23,
    },
    {
        "name": "Vinyl Underground",
        "description": "A basement record shop with 50,000+ vinyl records, live jazz on Thursdays, and the owner knows every album.",
        "category": "shop",
        "city": "Nashville",
        "state": "Tennessee",
        "country": "USA",
        "latitude": 36.1627,
        "longitude": -86.7816,
        "tags": ["vinyl", "music", "jazz", "vintage", "local"],
        "why_underrated": "Basement location, no sign outside, regulars-only vibe",
        "gem_score": 0.88,
        "avg_rating": 4.8,
        "review_count": 6,
    },
    {
        "name": "Firefly Night Kayaking",
        "description": "Guided bioluminescent kayak tours through mangrove tunnels. The water glows blue-green with every paddle stroke.",
        "category": "experience",
        "city": "Vieques",
        "state": "Puerto Rico",
        "country": "USA",
        "latitude": 18.1263,
        "longitude": -65.4401,
        "tags": ["kayaking", "bioluminescence", "night tour", "nature", "unique"],
        "why_underrated": "Hard to reach island, small operator, no major booking platforms",
        "gem_score": 0.93,
        "avg_rating": 5.0,
        "review_count": 4,
    },
    {
        "name": "The Sketch Gallery",
        "description": "An artist-run gallery in a converted garage featuring emerging local artists. Free entry, BYOB openings every first Friday.",
        "category": "art_gallery",
        "city": "Denver",
        "state": "Colorado",
        "country": "USA",
        "latitude": 39.7392,
        "longitude": -104.9903,
        "tags": ["art", "emerging artists", "free", "community", "gallery"],
        "why_underrated": "Garage venue, no reviews online, only promoted via flyers",
        "gem_score": 0.82,
        "avg_rating": 4.6,
        "review_count": 9,
    },
    {
        "name": "Ramen Tanaka",
        "description": "A 10-seat ramen counter run by a former Tokyo ramen master. 12-hour pork bone broth. Closes when the broth runs out.",
        "category": "restaurant",
        "city": "Chicago",
        "state": "Illinois",
        "country": "USA",
        "latitude": 41.8781,
        "longitude": -87.6298,
        "tags": ["ramen", "japanese", "authentic", "small", "chef-owned"],
        "why_underrated": "No fixed hours, tiny space, refuses to expand or franchise",
        "gem_score": 0.90,
        "avg_rating": 4.9,
        "review_count": 15,
    },
    {
        "name": "Whispering Pines Trail",
        "description": "A 3-mile loop through old-growth forest with a hidden waterfall at the midpoint. Almost no foot traffic.",
        "category": "park",
        "city": "Asheville",
        "state": "North Carolina",
        "country": "USA",
        "latitude": 35.5951,
        "longitude": -82.5515,
        "tags": ["hiking", "waterfall", "forest", "quiet", "nature"],
        "why_underrated": "Unmarked trailhead, not on AllTrails, locals guard it jealously",
        "gem_score": 0.87,
        "avg_rating": 4.8,
        "review_count": 5,
    },
]


async def init_database(seed: bool = True):
    settings = get_settings()
    engine = create_async_engine(settings.DATABASE_URL)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    print("Database tables created successfully.")

    if seed:
        session_factory = async_sessionmaker(engine, expire_on_commit=False)
        async with session_factory() as db:
            # Check if already seeded
            from sqlalchemy import select, func
            count = (await db.execute(select(func.count()).select_from(Place))).scalar()
            if count > 0:
                print(f"Database already has {count} places. Skipping seed.")
                await engine.dispose()
                return

            # Create demo user
            demo_user = User(
                id=str(uuid.uuid4()),
                email="demo@hiddengems.com",
                username="gem_hunter",
                hashed_password=hash_password("password123"),
                display_name="Demo Explorer",
                trust_score=0.8,
            )
            db.add(demo_user)
            await db.flush()

            # Seed places
            for p in SAMPLE_PLACES:
                place = Place(
                    id=str(uuid.uuid4()),
                    name=p["name"],
                    description=p["description"],
                    category=p["category"],
                    city=p["city"],
                    state=p["state"],
                    country=p["country"],
                    latitude=p["latitude"],
                    longitude=p["longitude"],
                    _tags=json.dumps(p["tags"]),
                    _photo_urls="[]",
                    why_underrated=p["why_underrated"],
                    gem_score=p["gem_score"],
                    avg_rating=p["avg_rating"],
                    review_count=p["review_count"],
                    status=PlaceStatus.APPROVED.value,
                )
                db.add(place)

            await db.commit()
            print(f"Seeded {len(SAMPLE_PLACES)} sample places and 1 demo user.")
            print("Demo login: demo@hiddengems.com / password123")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_database())
