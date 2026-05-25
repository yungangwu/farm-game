"""社交系统 API - 好友互访偷菜"""
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import and_, select, func, distinct
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth_deps import get_current_user
from app.core.database import get_db
from app.crud.farm import get_farm_by_owner
from app.crud.crop import get_crop_by_type
from app.models.farm import Farm
from app.models.inventory import Inventory
from app.models.plot import Plot
from app.models.social import Dog, Friendship, StealLog
from app.models.user import User

router = APIRouter(prefix="/social", tags=["social"])


# ============ 常量 ============
STEAL_RATE = 0.30          # 偷取30%产量
MAX_STEALS_PER_DAY = 10    # 每日偷菜上限
MAX_STEALS_PER_FRIEND = 2  # 每个好友每天最多偷2次
STEAL_COOLDOWN = 60        # 偷菜冷却60秒
MATURE_EXPIRE_HOURS = 24   # 成熟后24小时可被偷
DOG_FOOD_COST = 120        # 狗粮价格/天

# 狗品种: (名称, 抓贼率, 价格)
DOG_BREEDS = {
    "土狗": (70, 500),
    "牧羊犬": (85, 2000),
    "藏獒": (95, 10000),
}


# ============ Schemas ============
class FriendAddRequest(BaseModel):
    friend_username: str


class FriendResponse(BaseModel):
    user_id: str
    username: str
    nickname: str | None
    level: int
    online: bool = False


class StealResultResponse(BaseModel):
    success: bool
    crop_type: str
    crop_name: str
    quantity: int
    caught_by_dog: bool = False
    coins_lost: int = 0
    message: str


class DogInfoResponse(BaseModel):
    breed: str
    level: int
    catch_rate: float
    is_active: bool
    is_fed: bool
    dog_food_cost: int


# ============ 好友系统 ============

@router.post("/friends/add")
async def add_friend(
    payload: FriendAddRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """添加好友"""
    # 查找目标用户
    target = await db.execute(select(User).where(User.username == payload.friend_username))
    target_user = target.scalar_one_or_none()
    if target_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if target_user.id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot add yourself")

    # 检查好友上限
    friends_count = await db.execute(
        select(func.count()).where(Friendship.user_id == current_user.id)
    )
    count = friends_count.scalar() or 0
    max_friends = 50 + (current_user.level // 10) * 10
    if count >= min(max_friends, 200):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Max friends limit ({min(max_friends, 200)})")

    # 检查是否已是好友
    existing = await db.execute(
        select(Friendship).where(
            and_(
                Friendship.user_id == current_user.id,
                Friendship.friend_id == target_user.id,
            )
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already friends")

    # 双向添加
    db.add(Friendship(user_id=current_user.id, friend_id=target_user.id))
    db.add(Friendship(user_id=target_user.id, friend_id=current_user.id))
    await db.flush()
    return {"message": f"Added {target_user.username} as friend"}


@router.get("/friends")
async def list_friends(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[FriendResponse]:
    """获取好友列表"""
    result = await db.execute(
        select(User).join(
            Friendship, Friendship.friend_id == User.id
        ).where(Friendship.user_id == current_user.id)
    )
    friends = result.scalars().all()
    return [
        FriendResponse(
            user_id=str(f.id),
            username=f.username,
            nickname=f.nickname,
            level=f.level,
        )
        for f in friends
    ]


@router.get("/friends/{friend_id}/farm")
async def visit_friend_farm(
    friend_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """访问好友农场"""
    from app.schemas.farm import PlotResponse, FarmResponse

    # 检查是否是好友
    friend_check = await db.execute(
        select(Friendship).where(
            and_(
                Friendship.user_id == current_user.id,
                Friendship.friend_id == friend_id,
            )
        )
    )
    if not friend_check.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not friends")

    farm = await get_farm_by_owner(db, friend_id)
    if farm is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Friend has no farm")
    return FarmResponse.model_validate(farm)


# ============ 偷菜系统 ============

@router.post("/steal/{friend_id}/plot/{plot_index}", response_model=StealResultResponse)
async def steal_crop(
    friend_id: str,
    plot_index: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """偷好友的菜"""
    today_start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)

    # 检查每日偷菜次数
    daily_steals = await db.execute(
        select(func.count()).where(
            and_(
                StealLog.thief_id == current_user.id,
                StealLog.stolen_at >= today_start,
            )
        )
    )
    if (daily_steals.scalar() or 0) >= MAX_STEALS_PER_DAY:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=f"Max {MAX_STEALS_PER_DAY} steals per day")

    # 检查对该好友的偷菜次数
    friend_steals = await db.execute(
        select(func.count()).where(
            and_(
                StealLog.thief_id == current_user.id,
                StealLog.victim_id == friend_id,
                StealLog.stolen_at >= today_start,
            )
        )
    )
    if (friend_steals.scalar() or 0) >= MAX_STEALS_PER_FRIEND:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=f"Max {MAX_STEALS_PER_FRIEND} steals per friend per day")

    # 检查冷却时间
    last_steal = await db.execute(
        select(StealLog).where(
            and_(
                StealLog.thief_id == current_user.id,
            )
        ).order_by(StealLog.stolen_at.desc()).limit(1)
    )
    last = last_steal.scalar_one_or_none()
    if last and (datetime.now(UTC) - last.stolen_at).total_seconds() < STEAL_COOLDOWN:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=f"Steal cooldown: {STEAL_COOLDOWN}s")

    # 获取好友的地块
    farm = await get_farm_by_owner(db, friend_id)
    if farm is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Friend has no farm")

    plot_result = await db.execute(
        select(Plot).where(Plot.farm_id == farm.id, Plot.plot_index == plot_index)
    )
    plot = plot_result.scalar_one_or_none()
    if plot is None or plot.status != "mature" or not plot.crop_type:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Crop is not mature or empty")

    # 检查成熟时间是否超过24小时
    if plot.planted_at:
        # 简化: 检查是否已被偷过 (通过 steal_log 查)
        already_stolen = await db.execute(
            select(func.count()).where(
                and_(
                    StealLog.victim_id == friend_id,
                    StealLog.farm_id == farm.id,
                    StealLog.plot_index == plot_index,
                    StealLog.crop_type == plot.crop_type,
                    StealLog.stolen_at >= today_start,
                )
            )
        )
        if (already_stolen.scalar() or 0) > 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Already stolen from this plot today")

    # 检查看门狗
    dog_result = await db.execute(select(Dog).where(Dog.owner_id == friend_id))
    dog = dog_result.scalar_one_or_none()
    caught = False
    coins_lost = 0

    if dog and dog.is_active and dog.fed_at:
        time_since_fed = (datetime.now(UTC) - dog.fed_at.replace(tzinfo=UTC) if dog.fed_at.tzinfo is None else datetime.now(UTC) - dog.fed_at).total_seconds()
        if time_since_fed < 86400:  # 24小时内有效
            import random
            if random.random() * 100 < dog.catch_rate:
                caught = True
                coins_lost = random.randint(10, 30)
                current_user.coins = max(0, current_user.coins - coins_lost)

                await db.flush()
                return StealResultResponse(
                    success=False,
                    crop_type=plot.crop_type,
                    crop_name=plot.crop_type,
                    quantity=0,
                    caught_by_dog=True,
                    coins_lost=coins_lost,
                    message=f"🚨 被看门狗抓住了! 丢失{coins_lost}金币!",
                )

    # 偷菜成功
    crop = await get_crop_by_type(db, plot.crop_type)
    if crop is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop data not found")

    stolen_qty = max(1, int(crop.base_yield * STEAL_RATE))

    # 入自己的仓库
    inv = await db.execute(
        select(Inventory).where(
            and_(
                Inventory.owner_id == current_user.id,
                Inventory.item_type == "crop",
                Inventory.item_id == crop.type,
            )
        )
    )
    inv_item = inv.scalar_one_or_none()
    if inv_item is None:
        inv_item = Inventory(owner_id=current_user.id, item_type="crop", item_id=crop.type, quantity=stolen_qty)
        db.add(inv_item)
    else:
        inv_item.quantity += stolen_qty

    # 记录偷菜日志
    db.add(StealLog(
        thief_id=current_user.id,
        victim_id=friend_id,
        farm_id=farm.id,
        plot_index=plot_index,
        crop_type=plot.crop_type,
        quantity=stolen_qty,
    ))

    current_user.experience += 3  # 偷菜经验
    await db.flush()

    return StealResultResponse(
        success=True,
        crop_type=crop.type,
        crop_name=crop.name if hasattr(crop, 'name') else crop.type,
        quantity=stolen_qty,
        message=f"偷到了{stolen_qty}个{crop.type}!",
    )


# ============ 看门狗系统 ============

@router.get("/dog", response_model=DogInfoResponse)
async def get_dog(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取看门狗信息"""
    result = await db.execute(select(Dog).where(Dog.owner_id == current_user.id))
    dog = result.scalar_one_or_none()
    if dog is None:
        return DogInfoResponse(
            breed="无", level=0, catch_rate=0,
            is_active=False, is_fed=False, dog_food_cost=DOG_FOOD_COST,
        )
    is_fed = False
    if dog.fed_at:
        if dog.fed_at.tzinfo is None:
            fed = dog.fed_at.replace(tzinfo=UTC)
        else:
            fed = dog.fed_at
        is_fed = (datetime.now(UTC) - fed).total_seconds() < 86400
    return DogInfoResponse(
        breed=dog.breed, level=dog.level, catch_rate=dog.catch_rate,
        is_active=dog.is_active, is_fed=is_fed, dog_food_cost=DOG_FOOD_COST,
    )


@router.post("/dog/buy")
async def buy_dog(
    breed: str = "土狗",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """购买看门狗"""
    if breed not in DOG_BREEDS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid breed: {breed}. Options: {list(DOG_BREEDS.keys())}")

    catch_rate, price = DOG_BREEDS[breed]
    if current_user.coins < price:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Need {price} coins")

    existing = await db.execute(select(Dog).where(Dog.owner_id == current_user.id))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already have a dog")

    current_user.coins -= price
    dog = Dog(
        owner_id=current_user.id,
        breed=breed,
        level=1,
        catch_rate=catch_rate,
        fed_at=datetime.now(UTC),
        is_active=True,
    )
    db.add(dog)
    await db.flush()
    return {"message": f"Bought {breed}! Catch rate: {catch_rate}%", "coins_remaining": current_user.coins}


@router.post("/dog/feed")
async def feed_dog(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """喂狗（每天120金币）"""
    result = await db.execute(select(Dog).where(Dog.owner_id == current_user.id))
    dog = result.scalar_one_or_none()
    if dog is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No dog")

    if current_user.coins < DOG_FOOD_COST:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Need {DOG_FOOD_COST} coins for dog food")

    current_user.coins -= DOG_FOOD_COST
    dog.fed_at = datetime.now(UTC)
    await db.flush()
    return {"message": f"Dog fed! -{DOG_FOOD_COST} coins", "active_until": (datetime.now(UTC) + timedelta(days=1)).isoformat()}


# ============ 互访互助 ============

@router.post("/help/{friend_id}/plot/{plot_index}")
async def help_friend(
    friend_id: str,
    plot_index: int,
    action: str = "water",  # water, weed, pesticide
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """帮好友维护作物"""
    # 检查好友关系
    friend_check = await db.execute(
        select(Friendship).where(
            and_(Friendship.user_id == current_user.id, Friendship.friend_id == friend_id)
        )
    )
    if not friend_check.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not friends")

    farm = await get_farm_by_owner(db, friend_id)
    if farm is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No farm")

    plot_result = await db.execute(
        select(Plot).where(Plot.farm_id == farm.id, Plot.plot_index == plot_index)
    )
    plot = plot_result.scalar_one_or_none()
    if plot is None or plot.crop_type is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No crop on plot")

    exp_gain = 0
    coin_gain = 0
    if action == "water":
        plot.health = min(100, plot.health + 10)
        exp_gain = 5
    elif action == "weed":
        plot.health = min(100, plot.health + 15)
        exp_gain = 10
        coin_gain = 5
    elif action == "pesticide":
        plot.health = min(100, plot.health + 15)
        exp_gain = 10
        coin_gain = 5
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid action")

    current_user.experience += exp_gain
    current_user.coins += coin_gain
    await db.flush()

    return {"message": f"Helped friend! +{exp_gain}exp +{coin_gain}coins", "plot_health": plot.health}
