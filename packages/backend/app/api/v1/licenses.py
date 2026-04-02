import uuid

from fastapi import APIRouter, HTTPException, status

from app.core.deps import CurrentUser, DbSession, TenantId
from app.schemas.license import LicenseResponse, LicenseUpdate, LicenseUsageResponse
from app.services import license_service

router = APIRouter()


@router.get("", response_model=list[LicenseResponse])
async def list_licenses(db: DbSession, _user: CurrentUser, tenant_id: TenantId) -> list[LicenseResponse]:
    licenses = await license_service.get_licenses(db, tenant_id)
    return [LicenseResponse.model_validate(lic) for lic in licenses]


@router.put("/{license_id}", response_model=LicenseResponse)
async def update_license(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, license_id: uuid.UUID, data: LicenseUpdate
) -> LicenseResponse:
    lic = await license_service.update_license(db, license_id, tenant_id, data)
    if not lic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="License not found")
    return LicenseResponse.model_validate(lic)


@router.get("/usage", response_model=LicenseUsageResponse)
async def license_usage(db: DbSession, _user: CurrentUser, tenant_id: TenantId) -> LicenseUsageResponse:
    licenses = await license_service.get_licenses(db, tenant_id)
    if not licenses:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No license found for tenant")
    lic = licenses[0]
    usage_percent = (lic.used_count / lic.user_limit * 100) if lic.user_limit > 0 else 0.0
    return LicenseUsageResponse(
        tenant_id=tenant_id,
        plan=lic.plan,
        user_limit=lic.user_limit,
        used_count=lic.used_count,
        valid_until=lic.valid_until,
        usage_percent=round(usage_percent, 1),
    )
