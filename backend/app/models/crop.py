from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Crop(Base):
    __tablename__ = "crops"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    type: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    growth_time_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    sell_price: Mapped[int] = mapped_column(Integer, nullable=False)
    seed_price: Mapped[int] = mapped_column(Integer, nullable=False)
    xp_reward: Mapped[int] = mapped_column(Integer, nullable=False)
    stages: Mapped[int] = mapped_column(Integer, nullable=False, default=4, server_default="4")
    water_need_interval: Mapped[int] = mapped_column(Integer, nullable=False)


CROP_SEED_DATA = [
    {"name": "白菜", "type": "白菜", "growth_time_seconds": 120, "seed_price": 10, "sell_price": 25, "xp_reward": 5, "stages": 4, "water_need_interval": 60},
    {"name": "萝卜", "type": "萝卜", "growth_time_seconds": 180, "seed_price": 15, "sell_price": 40, "xp_reward": 8, "stages": 4, "water_need_interval": 90},
    {"name": "番茄", "type": "番茄", "growth_time_seconds": 300, "seed_price": 25, "sell_price": 70, "xp_reward": 15, "stages": 4, "water_need_interval": 120},
    {"name": "玉米", "type": "玉米", "growth_time_seconds": 480, "seed_price": 40, "sell_price": 100, "xp_reward": 25, "stages": 4, "water_need_interval": 180},
    {"name": "草莓", "type": "草莓", "growth_time_seconds": 600, "seed_price": 60, "sell_price": 160, "xp_reward": 40, "stages": 4, "water_need_interval": 240},
    {"name": "南瓜", "type": "南瓜", "growth_time_seconds": 900, "seed_price": 80, "sell_price": 220, "xp_reward": 55, "stages": 4, "water_need_interval": 300},
]
