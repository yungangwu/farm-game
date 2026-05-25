import asyncio
import logging
import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, text

from app.api.v1.router import v1_router
from app.core.config import settings
from app.core.database import AsyncSessionLocal, Base, engine
from app.core.logging_config import setup_logging
from app.core.redis import close_redis_client, get_redis_client
from app.models import CROP_SEED_DATA, Crop
from app.tasks.growth import shutdown_growth_scheduler, start_growth_scheduler
from app.ws.endpoints import router as ws_router
from app.ws.manager import manager

# Initialize structured logging
setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger("app.main")


def get_cors_origins() -> list[str]:
    """CORS origins: wildcard in dev, explicit list in production."""
    if settings.ENVIRONMENT == "development":
        return ["*"]
    raw = os.environ.get("CORS_ORIGINS", "")
    return [o.strip() for o in raw.split(",") if o.strip()] if raw else []


async def seed_crop_data() -> None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Crop.id).limit(1))
        if result.scalar_one_or_none() is not None:
            return
        db.add_all(Crop(**crop_data) for crop_data in CROP_SEED_DATA)
        await db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Starting FarmJoy backend (env=%s)", settings.ENVIRONMENT)
    async with engine.begin() as connection:
        if engine.dialect.name == "postgresql":
            await connection.execute(text("CREATE EXTENSION IF NOT EXISTS pgcrypto"))
        await connection.run_sync(Base.metadata.create_all)
    await seed_crop_data()

    redis = get_redis_client()
    subscriber_task = asyncio.create_task(manager.redis_subscriber(redis))
    start_growth_scheduler(AsyncSessionLocal, redis)
    logger.info("FarmJoy backend started successfully")
    try:
        yield
    finally:
        logger.info("Shutting down FarmJoy backend...")
        shutdown_growth_scheduler()
        subscriber_task.cancel()
        with suppress(asyncio.CancelledError):
            await subscriber_task
        await close_redis_client()
        await engine.dispose()
        logger.info("FarmJoy backend shut down complete")


app = FastAPI(title="FarmJoy Backend API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(v1_router, prefix="/api/v1")
app.include_router(ws_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
