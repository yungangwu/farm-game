"""社交系统模型"""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, String, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class Friendship(Base):
    """好友关系（双向）"""
    __tablename__ = "friendships"
    __table_args__ = (
        # 唯一约束: (user_id, friend_id) 不重复
        {"postgresql_ignore_search_path": False},
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    friend_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())


class StealLog(Base):
    """偷菜记录"""
    __tablename__ = "steal_logs"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    thief_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    victim_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    farm_id: Mapped[UUID] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), nullable=False)
    plot_index: Mapped[int] = mapped_column(Integer, nullable=False)
    crop_type: Mapped[str] = mapped_column(String(50), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    stolen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())


class Dog(Base):
    """看门狗"""
    __tablename__ = "dogs"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False, unique=True)
    breed: Mapped[str] = mapped_column(String(50), nullable=False, default="土狗", server_default="土狗")
    level: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")
    catch_rate: Mapped[float] = mapped_column(Integer, nullable=False, default=70, server_default="70")  # 抓贼概率%
    fed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Integer, nullable=False, default=True, server_default="1")
