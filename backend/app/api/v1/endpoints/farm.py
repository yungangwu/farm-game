from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth_deps import get_current_user
from app.core.database import get_db
from app.crud.farm import get_farm_by_owner, get_plot_by_index
from app.models.user import User
from app.schemas.farm import FarmResponse, PlotAction, PlotPlant, PlotResponse
from app.services.farm_service import (
    get_inventory,
    harvest_plot,
    pesticide_plot,
    plant_crop,
    remove_plot_crop,
    sell_inventory_item,
    water_plot,
    weed_plot,
)

router = APIRouter(prefix="/farm", tags=["farm"])


@router.get("/", response_model=FarmResponse)
async def get_farm(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> FarmResponse:
    farm = await get_farm_by_owner(db, current_user.id)
    if farm is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farm not found")
    return FarmResponse.model_validate(farm)


@router.post("/plot/{plot_index}/plant", response_model=PlotResponse)
async def plant(
    plot_index: int,
    payload: PlotPlant,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PlotResponse:
    plot = await plant_crop(db, current_user.id, plot_index, payload.crop_type)
    await db.commit()
    return PlotResponse.model_validate(plot)


@router.post("/plot/{plot_index}/action", response_model=PlotResponse)
async def action(
    plot_index: int,
    payload: PlotAction,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PlotResponse:
    farm = await get_farm_by_owner(db, current_user.id)
    if farm is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farm not found")
    plot = await get_plot_by_index(db, farm.id, plot_index)
    if plot is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plot not found")

    if payload.action == "water":
        plot = await water_plot(db, plot, current_user)
    elif payload.action == "weed":
        plot = await weed_plot(db, plot, current_user)
    elif payload.action == "pesticide":
        plot = await pesticide_plot(db, plot, current_user)
    elif payload.action == "harvest":
        plot = await harvest_plot(db, plot, current_user)
    else:
        plot = await remove_plot_crop(db, plot)

    await db.commit()
    return PlotResponse.model_validate(plot)


@router.post("/sell")
async def sell(
    crop_type: str,
    quantity: int = 1,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """出售仓库中的作物"""
    result = await sell_inventory_item(db, current_user, crop_type, quantity)
    await db.commit()
    return result


@router.get("/inventory")
async def list_inventory(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """查看仓库"""
    items = await get_inventory(db, current_user.id)
    return [
        {"item_type": item.item_type, "item_id": item.item_id, "quantity": item.quantity}
        for item in items
    ]
