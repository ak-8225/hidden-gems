from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    APP_NAME: str = "Hidden Gems API"
    VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database (SQLite for local dev, PostgreSQL for production)
    DATABASE_URL: str = "sqlite+aiosqlite:///./hidden_gems.db"
    REDIS_URL: str = "redis://localhost:6379/0"

    # Auth
    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    ALGORITHM: str = "HS256"

    # AI/ML
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    SENTIMENT_MODEL: str = "distilbert-base-uncased-finetuned-sst-2-english"

    # External APIs
    MAPBOX_TOKEN: str = ""
    GOOGLE_PLACES_API_KEY: str = ""

    # Elasticsearch
    ELASTICSEARCH_URL: str = "http://localhost:9200"

    # Gem Score Weights
    REVIEW_QUALITY_WEIGHT: float = 0.4
    AUTHENTICITY_WEIGHT: float = 0.3
    LOW_POPULARITY_WEIGHT: float = 0.2
    COMMUNITY_TRUST_WEIGHT: float = 0.1

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
