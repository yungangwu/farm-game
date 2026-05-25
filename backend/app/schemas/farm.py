from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PlotResponse(BaseModel):
    id: UUID
    plot_index: int
    crop_type: str | None = None
    planted_at: datetime | None = None
    growth_stage: int
    health: int
    status: str
    remaining_seconds: int | None = None

    model_config = ConfigDict(from_attributes=True)


class FarmResponse(BaseModel):
    id: UUID
    name: str
    max_plots: int
    plots: list[PlotResponse]

    model_config = ConfigDict(from_attributes=True)


class FarmCreate(BaseModel):
    name: str | None = Field(default=None, max_length=100)


class PlotPlant(BaseModel):
    crop_type: str


class PlotAction(BaseModel):
    action: Literal["water", "harvest", "remove", "weed", "pesticide"]
