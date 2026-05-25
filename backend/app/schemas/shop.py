from pydantic import BaseModel, ConfigDict, Field


class CropResponse(BaseModel):
    id: int
    name: str
    type: str
    growth_time_seconds: int
    sell_price: int
    seed_price: int
    xp_reward: int
    stages: int

    model_config = ConfigDict(from_attributes=True)


class BuyRequest(BaseModel):
    crop_type: str
    quantity: int = Field(default=1, ge=1, le=999)


class InventoryResponse(BaseModel):
    item_type: str
    item_id: str
    quantity: int

    model_config = ConfigDict(from_attributes=True)
