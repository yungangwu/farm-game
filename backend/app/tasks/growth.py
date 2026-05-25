import json
from datetime import UTC, datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import selectinload

from app.models.crop import Crop
from app.models.farm import Farm
from app.models.plot import Plot

scheduler = AsyncIOScheduler(timezone="UTC")


def _ensure_aware(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value


async def process_growth(session_factory: async_sessionmaker[AsyncSession], redis: Redis) -> None:
    async with session_factory() as db:
        # 处理成长
        result = await db.execute(
            select(Plot)
            .options(selectinload(Plot.farm))
            .where(Plot.status == "growing", Plot.crop_type.is_not(None), Plot.planted_at.is_not(None))
        )
        plots = list(result.scalars().all())
        if not plots:
            return

        crop_types = {plot.crop_type for plot in plots if plot.crop_type is not None}
        crops_result = await db.execute(select(Crop).where(Crop.type.in_(crop_types)))
        crops = {crop.type: crop for crop in crops_result.scalars().all()}
        now = datetime.now(UTC)

        for plot in plots:
            if plot.crop_type is None or plot.planted_at is None:
                continue
            crop = crops.get(plot.crop_type)
            if crop is None:
                continue

            elapsed_seconds = max(0, int((now - _ensure_aware(plot.planted_at)).total_seconds()))
            seconds_per_stage = crop.growth_time_seconds / crop.stages
            expected_stage = min(crop.stages, int(elapsed_seconds // seconds_per_stage))
            if expected_stage <= plot.growth_stage:
                continue

            plot.growth_stage = expected_stage
            plot.status = "mature" if expected_stage >= crop.stages else "growing"
            farm: Farm = plot.farm
            message = {
                "user_id": str(farm.owner_id),
                "farm_id": str(plot.farm_id),
                "plot_index": plot.plot_index,
                "new_stage": plot.growth_stage,
                "status": plot.status,
            }
            await redis.publish("farm:growth_events", json.dumps(message, ensure_ascii=False))

        # 健康值衰减 (每30分钟 -5%)
        # 仅对超过30分钟未维护的作物进行衰减
        decay_result = await db.execute(
            select(Plot).where(
                Plot.status.in_(["growing", "mature"]),
                Plot.crop_type.is_not(None),
                Plot.health > 0,
            )
        )
        decaying_plots = list(decay_result.scalars().all())
        for plot in decaying_plots:
            if plot.watered_at is not None:
                minutes_since_water = (now - _ensure_aware(plot.watered_at)).total_seconds() / 60
                if minutes_since_water >= 30:
                    # 每30分钟扣5%
                    decay = int(minutes_since_water // 30) * 5
                    plot.health = max(0, plot.health - decay)
            else:
                # 从未浇过水，直接衰减
                if plot.planted_at:
                    minutes_since_plant = (now - _ensure_aware(plot.planted_at)).total_seconds() / 60
                    decay = int(minutes_since_plant // 30) * 5
                    plot.health = max(0, plot.health - decay)

            # 健康值归零 → 枯萎
            if plot.health <= 0:
                plot.status = "withered"

        await db.commit()


def start_growth_scheduler(session_factory: async_sessionmaker[AsyncSession], redis: Redis) -> AsyncIOScheduler:
    if not scheduler.running:
        scheduler.add_job(
            process_growth,
            "interval",
            seconds=30,
            args=[session_factory, redis],
            id="farm_growth",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )
        scheduler.start()
    return scheduler


def shutdown_growth_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
