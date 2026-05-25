from fastapi import APIRouter

from app.api.v1.endpoints import auth, economy, farm, leaderboard, shop, social

v1_router = APIRouter()
v1_router.include_router(auth.router)
v1_router.include_router(farm.router)
v1_router.include_router(shop.router)
v1_router.include_router(economy.router)
v1_router.include_router(social.router)
v1_router.include_router(leaderboard.router)
