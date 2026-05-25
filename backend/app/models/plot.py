from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.farm import Farm


class Plot(Base):
    __tablename__ = "plots"
    __table_args__ = (UniqueConstraint("farm_id", "plot_index", name="uq_plot_farm_index"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    farm_id: Mapped[UUID] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    plot_index: Mapped[int] = mapped_column(Integer, nullable=False)
    crop_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    planted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    growth_stage: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    health: Mapped[int] = mapped_column(Integer, nullable=False, default=100, server_default="100")
    watered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="empty", server_default="empty")

    farm: Mapped[Farm] = relationship(back_populates="plots")
