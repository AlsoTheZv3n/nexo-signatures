import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_token(client: AsyncClient):
    response = await client.post("/api/v1/auth/token", json={
        "m365_tenant_id": "test-tenant-123",
        "user_id": "user@test.ch",
        "email": "user@test.ch",
        "role": "admin",
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_create_token_missing_fields(client: AsyncClient):
    response = await client.post("/api/v1/auth/token", json={
        "m365_tenant_id": "",
        "user_id": "",
        "email": "",
    })
    assert response.status_code == 400
