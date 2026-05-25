from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: UUID
    username: str
    nickname: str | None = None
    level: int
    experience: int
    coins: int
    diamonds: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class WxLoginRequest(BaseModel):
    code: str = Field(description="wx.login获取的code")


class WxLoginResponse(BaseModel):
    token: str
    user: UserResponse
