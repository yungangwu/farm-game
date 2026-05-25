from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.farm import Farm
from app.models.plot import Plot


async def get_farm_by_owner(db: AsyncSession, owner_id: UUID) -> Farm | None:
    result = await db.execute(
        select(Farm)
        .options(selectinload(Farm.plots))
        .where(Farm.owner_id == owner_id)
        .order_by(Farm.created_at.asc())
        .limit(1)
    )
    return result.scalar_one_or_none()


async def create_farm(db: AsyncSession, owner_id: UUID, name: str | None = None) -> Farm:
    farm = Farm(owner_id=owner_id, name=name or "我的农场")
    db.add(farm)
    await db.flush()
    for plot_index in range(farm.max_plots or 12):
        db.add(Plot(farm_id=farm.id, plot_index=plot_index))
    await db.flush()
    await db.refresh(farm, attribute_names=["plots"])
    return farm


async def get_plot_by_index(db: AsyncSession, farm_id: UUID, plot_index: int) -> Plot | None:
    result = await db.execute(select(Plot).where(Plot.farm_id == farm_id, Plot.plot_index == plot_index))
    return result.scalar_one_or_none()


async def update_plot(db: AsyncSession, plot: Plot) -> Plot:
    db.add(plot)
    await db.flush()
    await db.refresh(plot)
    return plot
