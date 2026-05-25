from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth_deps import get_current_user
from app.core.database import get_db
from app.crud.crop import get_all_crops
from app.models.user import User
from app.schemas.shop import BuyRequest, CropResponse, InventoryResponse
from app.services.farm_service import buy_seeds

router = APIRouter(prefix="/shop", tags=["shop"])


@router.get("/seeds", response_model=list[CropResponse])
async def list_seeds(db: AsyncSession = Depends(get_db)) -> list[CropResponse]:
    crops = await get_all_crops(db)
    return [CropResponse.model_validate(crop) for crop in crops]


@router.post("/buy", response_model=InventoryResponse)
async def buy(
    payload: BuyRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> InventoryResponse:
    item = await buy_seeds(db, current_user, payload.crop_type, payload.quantity)
    await db.commit()
    return InventoryResponse.model_validate(item)
