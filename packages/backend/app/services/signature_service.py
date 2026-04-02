import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.signature import Signature
from app.schemas.signature import SignatureCreate, SignatureUpdate


async def get_signatures(db: AsyncSession, tenant_id: uuid.UUID) -> list[Signature]:
    result = await db.execute(
        select(Signature).where(Signature.tenant_id == tenant_id).order_by(Signature.created_at.desc())
    )
    return list(result.scalars().all())


async def get_signature(db: AsyncSession, signature_id: uuid.UUID, tenant_id: uuid.UUID) -> Signature | None:
    result = await db.execute(
        select(Signature).where(Signature.id == signature_id, Signature.tenant_id == tenant_id)
    )
    return result.scalar_one_or_none()


async def create_signature(
    db: AsyncSession, tenant_id: uuid.UUID, data: SignatureCreate, created_by: str | None = None
) -> Signature:
    signature = Signature(**data.model_dump(), tenant_id=tenant_id, created_by=created_by)
    db.add(signature)
    await db.flush()
    await db.refresh(signature)
    return signature


async def update_signature(
    db: AsyncSession, signature_id: uuid.UUID, tenant_id: uuid.UUID, data: SignatureUpdate
) -> Signature | None:
    signature = await get_signature(db, signature_id, tenant_id)
    if not signature:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(signature, field, value)
    await db.flush()
    await db.refresh(signature)
    return signature


async def delete_signature(db: AsyncSession, signature_id: uuid.UUID, tenant_id: uuid.UUID) -> bool:
    signature = await get_signature(db, signature_id, tenant_id)
    if not signature:
        return False
    await db.delete(signature)
    await db.flush()
    return True
