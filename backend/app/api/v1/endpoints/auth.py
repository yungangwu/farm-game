from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth_deps import get_current_user
from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.crud.farm import create_farm
from app.crud.user import create_user, get_user_by_username
from app.models.user import User
from app.schemas.user import Token, UserCreate, UserLogin, UserResponse, WxLoginRequest, WxLoginResponse

router = APIRouter(prefix="/auth", tags=["auth"])


def _token_for_user(user: User) -> Token:
    return Token(access_token=create_access_token({"sub": str(user.id)}))


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)) -> Token:
    existing_user = await get_user_by_username(db, user_data.username)
    if existing_user is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already registered")

    try:
        user = await create_user(db, user_data)
        await create_farm(db, user.id, None)
        await db.commit()
        await db.refresh(user)
        return _token_for_user(user)
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already registered") from exc


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin, db: AsyncSession = Depends(get_db)) -> Token:
    user = await get_user_by_username(db, credentials.username)
    if user is None or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    return _token_for_user(user)


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.post("/wx-login", response_model=WxLoginResponse)
async def wx_login(req: WxLoginRequest, db: AsyncSession = Depends(get_db)) -> WxLoginResponse:
    """微信小程序登录: code → openid → 自动注册/登录 → JWT token"""
    import httpx
    from app.core.config import settings
    from app.core.security import create_access_token, get_password_hash
    from app.crud.user import get_user_by_openid, create_user
    from app.crud.farm import create_farm

    if not settings.WX_APPID or not settings.WX_APP_SECRET:
        raise HTTPException(status_code=500, detail="微信小程序未配置: 缺少WX_APPID或WX_APP_SECRET")

    # 1. code换取openid
    async with httpx.AsyncClient(timeout=10) as client:
        wx_res = await client.get(
            "https://api.weixin.qq.com/sns/jscode2session",
            params={
                "appid": settings.WX_APPID,
                "secret": settings.WX_APP_SECRET,
                "js_code": req.code,
                "grant_type": "authorization_code",
            },
        )
    wx_data = wx_res.json()
    openid = wx_data.get("openid")
    if not openid:
        raise HTTPException(status_code=401, detail=f"微信登录失败: {wx_data.get('errmsg', 'unknown')}")

    # 2. 查找或自动注册用户
    user = await get_user_by_openid(db, openid)
    if user is None:
        # 首次登录自动注册
        from app.schemas.user import UserCreate
        user_data = UserCreate(
            username=f"wx_{openid[:16]}",
            password=openid,  # 随机密码，小程序用户不用密码登录
        )
        try:
            user = await create_user(db, user_data)
            user.openid = openid
            await create_farm(db, user.id, None)
            await db.commit()
            await db.refresh(user)
        except Exception as exc:
            await db.rollback()
            raise HTTPException(status_code=500, detail="自动注册失败") from exc

    # 3. 生成JWT
    token = create_access_token({"sub": str(user.id)})

    return WxLoginResponse(
        token=token,
        user=UserResponse.model_validate(user),
    )
