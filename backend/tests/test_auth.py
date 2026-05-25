from httpx import AsyncClient


async def test_register(client: AsyncClient) -> None:
    response = await client.post("/api/v1/auth/register", json={"username": "alice", "password": "testpass123"})
    assert response.status_code == 201
    body = response.json()
    assert body["access_token"]
    assert body["token_type"] == "bearer"


async def test_login(client: AsyncClient) -> None:
    await client.post("/api/v1/auth/register", json={"username": "bob", "password": "testpass123"})
    response = await client.post("/api/v1/auth/login", json={"username": "bob", "password": "testpass123"})
    assert response.status_code == 200
    assert response.json()["access_token"]


async def test_register_duplicate(client: AsyncClient) -> None:
    payload = {"username": "chris", "password": "testpass123"}
    first_response = await client.post("/api/v1/auth/register", json=payload)
    second_response = await client.post("/api/v1/auth/register", json=payload)
    assert first_response.status_code == 201
    assert second_response.status_code == 409


async def test_get_me(client: AsyncClient) -> None:
    register_response = await client.post("/api/v1/auth/register", json={"username": "dana", "password": "testpass123"})
    token = register_response.json()["access_token"]
    response = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["username"] == "dana"
