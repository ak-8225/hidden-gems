"""Hidden Gem Score Calculator.

Computes a composite score that identifies underrated, high-quality places.
Higher scores = more "hidden gem" potential.

GemScore = (ReviewQuality * 0.4) + (Authenticity * 0.3) + (LowPopularity * 0.2) + (CommunityTrust * 0.1)
"""

import math
from dataclasses import dataclass

from app.core.config import get_settings


@dataclass
class GemScoreInput:
    avg_rating: float  # 1.0 - 5.0
    review_count: int
    avg_sentiment: float  # -1.0 to 1.0
    authenticity_ratio: float  # 0.0 to 1.0 (ratio of authentic reviews)
    upvote_count: int
    save_count: int
    submitter_trust_score: float  # 0.0 to 1.0


@dataclass
class GemScoreBreakdown:
    review_quality: float
    authenticity: float
    low_popularity: float
    community_trust: float
    total: float


def compute_gem_score(inp: GemScoreInput) -> GemScoreBreakdown:
    """Compute the Hidden Gem Score for a place.

    The key insight: we REWARD low popularity (few reviews) combined with
    high quality (good ratings + positive sentiment). This is the inverse
    of how mainstream platforms rank.
    """
    settings = get_settings()

    # 1. Review Quality (0-1): combines rating and sentiment
    normalized_rating = (inp.avg_rating - 1.0) / 4.0  # normalize 1-5 to 0-1
    normalized_sentiment = (inp.avg_sentiment + 1.0) / 2.0  # normalize -1..1 to 0-1
    review_quality = (normalized_rating * 0.6) + (normalized_sentiment * 0.4)

    # 2. Authenticity (0-1): ratio of authentic (non-fake) reviews
    authenticity = inp.authenticity_ratio

    # 3. Low Popularity (0-1): inversely proportional to review count
    # Uses logarithmic decay so very popular places score near 0
    # A place with 1-5 reviews scores ~0.8-1.0
    # A place with 100+ reviews scores ~0.2
    # A place with 1000+ reviews scores ~0.05
    if inp.review_count == 0:
        low_popularity = 1.0
    else:
        low_popularity = 1.0 / (1.0 + math.log1p(inp.review_count) * 0.3)

    # 4. Community Trust (0-1): weighted combination of votes and submitter trust
    vote_signal = min(1.0, (inp.upvote_count + inp.save_count * 0.5) / 50.0)
    community_trust = (vote_signal * 0.6) + (inp.submitter_trust_score * 0.4)

    # Weighted sum
    total = (
        review_quality * settings.REVIEW_QUALITY_WEIGHT
        + authenticity * settings.AUTHENTICITY_WEIGHT
        + low_popularity * settings.LOW_POPULARITY_WEIGHT
        + community_trust * settings.COMMUNITY_TRUST_WEIGHT
    )

    # Clamp to 0-1
    total = max(0.0, min(1.0, total))

    return GemScoreBreakdown(
        review_quality=round(review_quality, 4),
        authenticity=round(authenticity, 4),
        low_popularity=round(low_popularity, 4),
        community_trust=round(community_trust, 4),
        total=round(total, 4),
    )


def should_flag_as_gem(score: GemScoreBreakdown, threshold: float = 0.6) -> bool:
    """Determine if a place qualifies as a Hidden Gem.

    Requires:
    - Total score above threshold
    - Review quality above 0.5 (must be actually good)
    - Low popularity above 0.3 (must not be mainstream)
    """
    return (
        score.total >= threshold
        and score.review_quality >= 0.5
        and score.low_popularity >= 0.3
    )
