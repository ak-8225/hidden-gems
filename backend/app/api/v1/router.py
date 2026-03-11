from fastapi import APIRouter

from app.api.v1.endpoints import auth, places, reviews, recommendations

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(places.router)
api_router.include_router(reviews.router)
api_router.include_router(recommendations.router)
