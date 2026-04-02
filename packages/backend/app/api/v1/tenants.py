import uuid

from fastapi import APIRouter, HTTPException, status

from app.core.deps import CurrentUser, DbSession
from app.schemas.tenant import TenantCreate, TenantResponse, TenantUpdate
from app.services import tenant_service

router = APIRouter()


@router.get("", response_model=list[TenantResponse])
async def list_tenants(db: DbSession, _user: CurrentUser) -> list[TenantResponse]:
    tenants = await tenant_service.get_tenants(db)
    return [TenantResponse.model_validate(t) for t in tenants]


@router.post("", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
async def create_tenant(db: DbSession, _user: CurrentUser, data: TenantCreate) -> TenantResponse:
    tenant = await tenant_service.create_tenant(db, data)
    return TenantResponse.model_validate(tenant)


@router.get("/{tenant_id}", response_model=TenantResponse)
async def get_tenant(db: DbSession, _user: CurrentUser, tenant_id: uuid.UUID) -> TenantResponse:
    tenant = await tenant_service.get_tenant(db, tenant_id)
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return TenantResponse.model_validate(tenant)


@router.put("/{tenant_id}", response_model=TenantResponse)
async def update_tenant(
    db: DbSession, _user: CurrentUser, tenant_id: uuid.UUID, data: TenantUpdate
) -> TenantResponse:
    tenant = await tenant_service.update_tenant(db, tenant_id, data)
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return TenantResponse.model_validate(tenant)


@router.delete("/{tenant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tenant(db: DbSession, _user: CurrentUser, tenant_id: uuid.UUID) -> None:
    deleted = await tenant_service.delete_tenant(db, tenant_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")


@router.post("/{tenant_id}/onboard")
async def onboard_tenant(db: DbSession, _user: CurrentUser, tenant_id: uuid.UUID) -> dict[str, str]:
    tenant = await tenant_service.get_tenant(db, tenant_id)
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    # In production: trigger Exchange connector setup via onboarding service
    return {"status": "onboarding_initiated", "tenant_id": str(tenant_id)}


@router.get("/{tenant_id}/status")
async def tenant_status(db: DbSession, _user: CurrentUser, tenant_id: uuid.UUID) -> dict:
    tenant = await tenant_service.get_tenant(db, tenant_id)
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return {
        "tenant_id": str(tenant_id),
        "status": tenant.status,
        "onboarded": tenant.onboarded_at is not None,
    }
