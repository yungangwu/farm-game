from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.crop import Crop


async def get_all_crops(db: AsyncSession) -> list[Crop]:
    result = await db.execute(select(Crop).order_by(Crop.id.asc()))
    return list(result.scalars().all())


async def get_crop_by_type(db: AsyncSession, crop_type: str) -> Crop | None:
    result = await db.execute(select(Crop).where(Crop.type == crop_type))
    return result.scalar_one_or_none()
