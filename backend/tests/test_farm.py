from collections.abc import Awaitable, Callable
from uuid import UUID

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.inventory import Inventory


async def test_get_farm(client: AsyncClient, create_test_user: Callable[[str, str], Awaitable[str]]) -> None:
    token = await create_test_user("farm_owner", "password123")
    response = await client.get("/api/v1/farm/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "我的农场"
    assert body["max_plots"] == 12
    assert len(body["plots"]) == 12


async def test_plant(
    client: AsyncClient,
    db_session: AsyncSession,
    create_test_user: Callable[[str, str], Awaitable[str]],
) -> None:
    token = await create_test_user("planter", "password123")
    me_response = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    user_id = me_response.json()["id"]
    db_session.add(Inventory(owner_id=UUID(user_id), item_type="seed", item_id="白菜", quantity=1))
    await db_session.commit()

    response = await client.post(
        "/api/v1/farm/plot/0/plant",
        headers={"Authorization": f"Bearer {token}"},
        json={"crop_type": "白菜"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["crop_type"] == "白菜"
    assert body["status"] == "growing"


async def test_water(
    client: AsyncClient,
    db_session: AsyncSession,
    create_test_user: Callable[[str, str], Awaitable[str]],
) -> None:
    token = await create_test_user("waterer", "password123")
    me_response = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    user_id = me_response.json()["id"]
    db_session.add(Inventory(owner_id=UUID(user_id), item_type="seed", item_id="白菜", quantity=1))
    await db_session.commit()
    await client.post("/api/v1/farm/plot/0/plant", headers={"Authorization": f"Bearer {token}"}, json={"crop_type": "白菜"})

    response = await client.post(
        "/api/v1/farm/plot/0/action",
        headers={"Authorization": f"Bearer {token}"},
        json={"action": "water"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "growing"


@pytest.mark.skip(reason="Harvest depends on crop maturity timing")
async def test_harvest(client: AsyncClient) -> None:
    pass
