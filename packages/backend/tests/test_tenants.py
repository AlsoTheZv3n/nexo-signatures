import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_and_list_tenants(client: AsyncClient, auth_headers: dict):
    # Create tenant
    response = await client.post("/api/v1/tenants", json={
        "name": "Test AG",
        "m365_tenant_id": "aaaa-bbbb-cccc",
        "subdomain": "testag",
        "mode": "combo",
    }, headers=auth_headers)
    assert response.status_code == 201
    tenant = response.json()
    assert tenant["name"] == "Test AG"
    assert tenant["subdomain"] == "testag"
    tenant_id = tenant["id"]

    # List tenants
    response = await client.get("/api/v1/tenants", headers=auth_headers)
    assert response.status_code == 200
    tenants = response.json()
    assert len(tenants) >= 1

    # Get single tenant
    response = await client.get(f"/api/v1/tenants/{tenant_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Test AG"

    # Update tenant
    response = await client.put(f"/api/v1/tenants/{tenant_id}", json={
        "name": "Test AG Updated",
    }, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Test AG Updated"

    # Delete tenant
    response = await client.delete(f"/api/v1/tenants/{tenant_id}", headers=auth_headers)
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_get_nonexistent_tenant(client: AsyncClient, auth_headers: dict):
    response = await client.get("/api/v1/tenants/00000000-0000-0000-0000-000000000000", headers=auth_headers)
    assert response.status_code == 404
