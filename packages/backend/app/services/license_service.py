import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.license import License
from app.schemas.license import LicenseUpdate


async def get_licenses(db: AsyncSession, tenant_id: uuid.UUID) -> list[License]:
    result = await db.execute(
        select(License).where(License.tenant_id == tenant_id).order_by(License.created_at.desc())
    )
    return list(result.scalars().all())


async def get_license(db: AsyncSession, license_id: uuid.UUID, tenant_id: uuid.UUID) -> License | None:
    result = await db.execute(
        select(License).where(License.id == license_id, License.tenant_id == tenant_id)
    )
    return result.scalar_one_or_none()


async def update_license(
    db: AsyncSession, license_id: uuid.UUID, tenant_id: uuid.UUID, data: LicenseUpdate
) -> License | None:
    lic = await get_license(db, license_id, tenant_id)
    if not lic:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(lic, field, value)
    await db.flush()
    await db.refresh(lic)
    return lic
