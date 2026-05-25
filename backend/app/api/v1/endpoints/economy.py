"""等级、经济系统 API"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth_deps import get_current_user
from app.core.database import get_db
from app.data.economy import (
    DAILY_SIGNIN_REWARDS,
    calculate_level,
    get_exp_for_level,
    get_land_unlock_table,
    get_max_plots_by_level,
    get_next_land_unlock,
    LAND_LEVEL_TABLE,
)
from app.models.farm import Farm
from app.models.plot import Plot
from app.models.user import User

router = APIRouter(prefix="/economy", tags=["economy"])


class PlayerStatusResponse(BaseModel):
    username: str
    nickname: str | None
    level: int
    exp: int
    exp_to_next: int
    coins: int
    diamonds: int
    max_plots: int
    plots_unlocked: int
    next_unlock: dict | None = None


class LandUpgradeResponse(BaseModel):
    plot_index: int
    new_level: int
    multiplier: float
    cost: int
    coins_remaining: int


class SigninResponse(BaseModel):
    day: int
    coins_gained: int
    exp_gained: int
    diamonds_gained: int
    new_coins: int
    new_exp: int
    new_level: int


@router.get("/status", response_model=PlayerStatusResponse)
async def get_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PlayerStatusResponse:
    level, exp, exp_next = calculate_level(current_user.experience)
    current_user.level = level

    # 获取农场信息
    farm_result = await db.execute(select(Farm).where(Farm.owner_id == current_user.id))
    farm = farm_result.scalar_one_or_none()
    max_plots = farm.max_plots if farm else 6
    plots_count = farm.plots.count() if farm else 0

    next_unlock = get_next_land_unlock(level)

    return PlayerStatusResponse(
        username=current_user.username,
        nickname=current_user.nickname,
        level=level,
        exp=exp,
        exp_to_next=exp_next,
        coins=current_user.coins,
        diamonds=current_user.diamonds,
        max_plots=get_max_plots_by_level(level),
        plots_unlocked=max_plots,
        next_unlock=next_unlock,
    )


@router.post("/land/unlock")
async def unlock_land(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """解锁新土地"""
    farm_result = await db.execute(select(Farm).where(Farm.owner_id == current_user.id))
    farm = farm_result.scalar_one_or_none()
    if farm is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farm not found")

    level, _, _ = calculate_level(current_user.experience)
    next_unlock = get_next_land_unlock(level)

    if next_unlock is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="All land already unlocked")

    if current_user.coins < next_unlock["cost"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Need {next_unlock['cost']} coins")

    # 扣费 + 增加地块
    current_user.coins -= next_unlock["cost"]
    new_count = farm.max_plots + next_unlock["plots"]
    farm.max_plots = new_count

    # 创建新地块
    for i in range(farm.max_plots - next_unlock["plots"], new_count):
        plot = Plot(farm_id=farm.id, plot_index=i)
        db.add(plot)

    await db.flush()
    return {
        "message": f"Unlocked {next_unlock['plots']} new plots!",
        "new_max_plots": new_count,
        "cost": next_unlock["cost"],
        "coins_remaining": current_user.coins,
    }


@router.post("/land/{plot_index}/upgrade", response_model=LandUpgradeResponse)
async def upgrade_land(
    plot_index: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """升级土地等级以提高产量"""
    farm_result = await db.execute(select(Farm).where(Farm.owner_id == current_user.id))
    farm = farm_result.scalar_one_or_none()
    if farm is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farm not found")

    plot_result = await db.execute(
        select(Plot).where(Plot.farm_id == farm.id, Plot.plot_index == plot_index)
    )
    plot = plot_result.scalar_one_or_none()
    if plot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plot not found")

    # 读取当前等级 (用 plot.health 范围之外的字段，但我们用 Plot 的额外字段)
    current_level = getattr(plot, "land_level", 1)
    if current_level >= 5:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Land already max level")

    next_lvl = current_level + 1
    if next_lvl not in LAND_LEVEL_TABLE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid level")

    multiplier, cost = LAND_LEVEL_TABLE[next_lvl]
    if current_user.coins < cost:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Need {cost} coins")

    current_user.coins -= cost
    # 简化: 用 plot 的某个字段存储等级 (后续可加 migration)
    # 暂用 health 做兼容: 不修改 plot 结构
    setattr(plot, "land_level", next_lvl)

    await db.flush()
    return LandUpgradeResponse(
        plot_index=plot_index,
        new_level=next_lvl,
        multiplier=multiplier,
        cost=cost,
        coins_remaining=current_user.coins,
    )


@router.post("/signin", response_model=SigninResponse)
async def daily_signin(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """每日签到"""
    # 简化: 每次签到都给第1天奖励（后续需要记录连续签到天数）
    reward = DAILY_SIGNIN_REWARDS[1]
    coins_gained = reward["coins"]
    exp_gained = reward["exp"]
    diamonds_gained = reward.get("diamonds", 0)

    current_user.coins += coins_gained
    current_user.experience += exp_gained
    current_user.diamonds += diamonds_gained

    # 重新计算等级
    new_level, _, _ = calculate_level(current_user.experience)
    current_user.level = new_level

    await db.flush()
    await db.refresh(current_user)

    return SigninResponse(
        day=1,
        coins_gained=coins_gained,
        exp_gained=exp_gained,
        diamonds_gained=diamonds_gained,
        new_coins=current_user.coins,
        new_exp=current_user.experience,
        new_level=new_level,
    )
