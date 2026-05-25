"""排行榜和成就系统 API"""
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth_deps import get_current_user
from app.core.database import get_db
from app.models.achievement import AchievementDef, UserAchievement, ACHIEVEMENT_DEFS_DATA
from app.models.user import User

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


# ============ Schemas ============
class LeaderboardEntry(BaseModel):
    rank: int
    user_id: str
    username: str
    nickname: str | None
    level: int
    value: int


class AchievementDefResponse(BaseModel):
    id: str
    name: str
    description: str
    category: str
    target_value: int
    coins_reward: int
    diamonds_reward: int
    xp_reward: int
    icon: str


class AchievementProgressResponse(BaseModel):
    achievement_id: str
    name: str
    description: str
    category: str
    icon: str
    current_value: int
    target_value: int
    completed: bool
    reward_claimed: bool


class AchievementClaimResponse(BaseModel):
    achievement_id: str
    name: str
    coins_reward: int
    diamonds_reward: int
    xp_reward: int
    new_coins: int
    new_diamonds: int


# ============ 排行榜 ============

@router.get("/coins", response_model=list[LeaderboardEntry])
async def coins_leaderboard(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
) -> list[LeaderboardEntry]:
    """金币排行榜"""
    result = await db.execute(
        select(User).order_by(User.coins.desc()).limit(limit)
    )
    users = result.scalars().all()
    return [
        LeaderboardEntry(
            rank=i + 1,
            user_id=str(u.id),
            username=u.username,
            nickname=u.nickname,
            level=u.level,
            value=u.coins,
        )
        for i, u in enumerate(users)
    ]


@router.get("/level", response_model=list[LeaderboardEntry])
async def level_leaderboard(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
) -> list[LeaderboardEntry]:
    """等级排行榜"""
    result = await db.execute(
        select(User).order_by(User.level.desc(), User.experience.desc()).limit(limit)
    )
    users = result.scalars().all()
    return [
        LeaderboardEntry(
            rank=i + 1,
            user_id=str(u.id),
            username=u.username,
            nickname=u.nickname,
            level=u.level,
            value=u.experience,
        )
        for i, u in enumerate(users)
    ]


@router.get("/friends/coins")
async def friends_coins_leaderboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[LeaderboardEntry]:
    """好友金币排行"""
    from app.models.social import Friendship

    friends_result = await db.execute(
        select(Friendship.friend_id).where(Friendship.user_id == current_user.id)
    )
    friend_ids = [f for f, in friends_result.all()]
    if not friend_ids:
        return []

    result = await db.execute(
        select(User).where(User.id.in_(friend_ids)).order_by(User.coins.desc())
    )
    users = result.scalars().all()
    return [
        LeaderboardEntry(
            rank=i + 1,
            user_id=str(u.id),
            username=u.username,
            nickname=u.nickname,
            level=u.level,
            value=u.coins,
        )
        for i, u in enumerate(users)
    ]


# ============ 成就系统 ============

@router.get("/achievements/definitions")
async def list_achievement_defs(
    db: AsyncSession = Depends(get_db),
) -> list[AchievementDefResponse]:
    """获取所有成就定义"""
    result = await db.execute(
        select(AchievementDef).order_by(AchievementDef.sort_order)
    )
    defs = result.scalars().all()

    # 如果数据库为空，从静态数据填充
    if not defs:
        for data in ACHIEVEMENT_DEFS_DATA:
            ad = AchievementDef(**data)
            db.add(ad)
        await db.flush()
        result = await db.execute(select(AchievementDef).order_by(AchievementDef.sort_order))
        defs = result.scalars().all()

    return [
        AchievementDefResponse(
            id=d.id, name=d.name, description=d.description,
            category=d.category, target_value=d.target_value,
            coins_reward=d.coins_reward, diamonds_reward=d.diamonds_reward,
            xp_reward=d.xp_reward, icon=d.icon,
        )
        for d in defs
    ]


@router.get("/achievements/my")
async def my_achievements(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[AchievementProgressResponse]:
    """获取我的成就进度"""
    # 确保成就定义存在
    await list_achievement_defs(db)

    result = await db.execute(
        select(AchievementDef).order_by(AchievementDef.sort_order)
    )
    defs = result.scalars().all()

    responses = []
    for ad in defs:
        progress = await db.execute(
            select(UserAchievement).where(
                and_(
                    UserAchievement.user_id == str(current_user.id),
                    UserAchievement.achievement_id == ad.id,
                )
            )
        )
        ua = progress.scalar_one_or_none()
        responses.append(AchievementProgressResponse(
            achievement_id=ad.id,
            name=ad.name,
            description=ad.description,
            category=ad.category,
            icon=ad.icon,
            current_value=ua.current_value if ua else 0,
            target_value=ad.target_value,
            completed=ua.completed if ua else False,
            reward_claimed=ua.reward_claimed if ua else False,
        ))
    return responses


@router.post("/achievements/{achievement_id}/claim", response_model=AchievementClaimResponse)
async def claim_achievement(
    achievement_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """领取成就奖励"""
    # 获取成就定义
    ad_result = await db.execute(select(AchievementDef).where(AchievementDef.id == achievement_id))
    ad = ad_result.scalar_one_or_none()
    if ad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Achievement not found")

    # 获取用户进度
    ua_result = await db.execute(
        select(UserAchievement).where(
            and_(
                UserAchievement.user_id == str(current_user.id),
                UserAchievement.achievement_id == achievement_id,
            )
        )
    )
    ua = ua_result.scalar_one_or_none()
    if ua is None or not ua.completed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Achievement not completed")
    if ua.reward_claimed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reward already claimed")

    # 发放奖励
    current_user.coins += ad.coins_reward
    current_user.diamonds += ad.diamonds_reward
    current_user.experience += ad.xp_reward
    ua.reward_claimed = True

    await db.flush()
    await db.refresh(current_user)

    return AchievementClaimResponse(
        achievement_id=ad.id,
        name=ad.name,
        coins_reward=ad.coins_reward,
        diamonds_reward=ad.diamonds_reward,
        xp_reward=ad.xp_reward,
        new_coins=current_user.coins,
        new_diamonds=current_user.diamonds,
    )
