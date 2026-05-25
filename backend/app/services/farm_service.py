from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.crop import get_crop_by_type
from app.crud.farm import get_farm_by_owner, get_plot_by_index
from app.models.inventory import Inventory
from app.models.plot import Plot
from app.models.user import User


def _now() -> datetime:
    return datetime.now(UTC)


async def _get_inventory_item(db: AsyncSession, owner_id: UUID, item_type: str, item_id: str) -> Inventory | None:
    result = await db.execute(
        select(Inventory).where(
            Inventory.owner_id == owner_id,
            Inventory.item_type == item_type,
            Inventory.item_id == item_id,
        )
    )
    return result.scalar_one_or_none()


async def _add_inventory_quantity(db: AsyncSession, owner_id: UUID, item_type: str, item_id: str, quantity: int) -> Inventory:
    item = await _get_inventory_item(db, owner_id, item_type, item_id)
    if item is None:
        item = Inventory(owner_id=owner_id, item_type=item_type, item_id=item_id, quantity=quantity)
        db.add(item)
    else:
        item.quantity += quantity
    await db.flush()
    await db.refresh(item)
    return item


async def plant_crop(db: AsyncSession, user_id: UUID, plot_index: int, crop_type: str) -> Plot:
    farm = await get_farm_by_owner(db, user_id)
    if farm is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farm not found")
    if plot_index < 0 or plot_index >= farm.max_plots:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plot not found")

    crop = await get_crop_by_type(db, crop_type)
    if crop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found")

    # 检查等级限制
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()

    plot = await get_plot_by_index(db, farm.id, plot_index)
    if plot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plot not found")
    if plot.status != "empty" or plot.crop_type is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Plot is not empty")

    # 直接扣金币买种子（简化流程）
    if user and user.coins < crop.seed_price:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Not enough coins")
    if user:
        user.coins -= crop.seed_price
        user.experience += 2  # 种植经验

    planted_at = _now()
    plot.crop_type = crop.type
    plot.planted_at = planted_at
    plot.watered_at = planted_at
    plot.growth_stage = 0
    plot.health = 100
    plot.status = "growing"
    await db.flush()
    await db.refresh(plot)
    return plot


async def water_plot(db: AsyncSession, plot: Plot, user: User | None = None) -> Plot:
    if plot.status not in {"planting", "growing", "mature"} or plot.crop_type is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Plot has no crop to water")
    plot.watered_at = _now()
    if plot.health < 100:
        plot.health = min(100, plot.health + 10)
    if user:
        user.experience += 3  # 浇水经验
    await db.flush()
    await db.refresh(plot)
    return plot


async def weed_plot(db: AsyncSession, plot: Plot, user: User | None = None) -> Plot:
    """除草"""
    if plot.status not in {"growing", "mature"} or plot.crop_type is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No crop to weed")
    if plot.health >= 100:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No weeds here")
    plot.health = min(100, plot.health + 15)
    if user:
        user.experience += 5  # 除草经验
    await db.flush()
    await db.refresh(plot)
    return plot


async def pesticide_plot(db: AsyncSession, plot: Plot, user: User | None = None) -> Plot:
    """杀虫"""
    if plot.status not in {"growing", "mature"} or plot.crop_type is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No crop to pesticide")
    if plot.health >= 100:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No pests here")
    plot.health = min(100, plot.health + 15)
    if user:
        user.experience += 5  # 杀虫经验
    await db.flush()
    await db.refresh(plot)
    return plot


async def harvest_plot(db: AsyncSession, plot: Plot, user: User) -> Plot:
    if plot.status != "mature" or plot.crop_type is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Crop is not mature")

    crop = await get_crop_by_type(db, plot.crop_type)
    if crop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found")

    # 健康值影响产量
    health_multiplier = max(0, plot.health / 100.0)
    actual_yield = max(1, int(crop.base_yield * health_multiplier))

    # 收获物入仓
    await _add_inventory_quantity(db, user.id, "crop", crop.type, actual_yield)

    # 金币和经验
    total_sell = crop.sell_price * actual_yield
    user.coins += total_sell
    user.experience += crop.xp_reward * actual_yield

    # 升级检查: N × 100 × (1 + N/10)
    level = user.level
    while True:
        needed = int(level * 100 * (1 + level / 10))
        if user.experience >= needed:
            user.experience -= needed
            level += 1
        else:
            break
    user.level = level

    plot.crop_type = None
    plot.planted_at = None
    plot.growth_stage = 0
    plot.health = 100
    plot.watered_at = None
    plot.status = "empty"
    await db.flush()
    await db.refresh(plot)
    await db.refresh(user)
    return plot


async def remove_plot_crop(db: AsyncSession, plot: Plot) -> Plot:
    if plot.status == "empty" and plot.crop_type is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Plot is already empty")
    if plot.status != "withered":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only withered crops can be removed")
    plot.crop_type = None
    plot.planted_at = None
    plot.growth_stage = 0
    plot.health = 100
    plot.watered_at = None
    plot.status = "empty"
    await db.flush()
    await db.refresh(plot)
    return plot


async def sell_inventory_item(db: AsyncSession, user: User, crop_type: str, quantity: int) -> dict:
    """出售仓库中的作物"""
    item = await _get_inventory_item(db, user.id, "crop", crop_type)
    if item is None or item.quantity < quantity:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Not enough items in inventory")

    crop = await get_crop_by_type(db, crop_type)
    if crop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found")

    total = crop.sell_price * quantity
    item.quantity -= quantity
    if item.quantity <= 0:
        await db.delete(item)
    user.coins += total

    await db.flush()
    await db.refresh(user)
    return {"crop_type": crop_type, "quantity": quantity, "total_coins": total, "new_balance": user.coins}


async def get_inventory(db: AsyncSession, user_id: UUID) -> list[Inventory]:
    """获取用户仓库"""
    result = await db.execute(
        select(Inventory).where(Inventory.owner_id == user_id, Inventory.quantity > 0)
    )
    return list(result.scalars().all())


async def buy_seeds(db: AsyncSession, user: User, crop_type: str, quantity: int) -> Inventory:
    crop = await get_crop_by_type(db, crop_type)
    if crop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found")

    total_price = crop.seed_price * quantity
    if user.coins < total_price:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Not enough coins")

    user.coins -= total_price
    item = await _add_inventory_quantity(db, user.id, "seed", crop.type, quantity)
    await db.flush()
    await db.refresh(user)
    return item
