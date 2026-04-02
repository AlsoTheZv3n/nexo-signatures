import uuid

from fastapi import APIRouter, HTTPException, status

from app.core.deps import CurrentUser, DbSession, TenantId
from app.schemas.signature import SignatureCreate, SignatureResponse, SignatureUpdate
from app.services import signature_service

router = APIRouter()


@router.get("", response_model=list[SignatureResponse])
async def list_signatures(
    db: DbSession, user: CurrentUser, tenant_id: TenantId
) -> list[SignatureResponse]:
    sigs = await signature_service.get_signatures(db, tenant_id)
    return [SignatureResponse.model_validate(s) for s in sigs]


@router.post("", response_model=SignatureResponse, status_code=status.HTTP_201_CREATED)
async def create_signature(
    db: DbSession, user: CurrentUser, tenant_id: TenantId, data: SignatureCreate
) -> SignatureResponse:
    sig = await signature_service.create_signature(db, tenant_id, data, created_by=user.sub)
    return SignatureResponse.model_validate(sig)


@router.get("/{signature_id}", response_model=SignatureResponse)
async def get_signature(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, signature_id: uuid.UUID
) -> SignatureResponse:
    sig = await signature_service.get_signature(db, signature_id, tenant_id)
    if not sig:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Signature not found")
    return SignatureResponse.model_validate(sig)


@router.put("/{signature_id}", response_model=SignatureResponse)
async def update_signature(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, signature_id: uuid.UUID, data: SignatureUpdate
) -> SignatureResponse:
    sig = await signature_service.update_signature(db, signature_id, tenant_id, data)
    if not sig:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Signature not found")
    return SignatureResponse.model_validate(sig)


@router.delete("/{signature_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_signature(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, signature_id: uuid.UUID
) -> None:
    deleted = await signature_service.delete_signature(db, signature_id, tenant_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Signature not found")


@router.get("/{signature_id}/preview")
async def preview_signature(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, signature_id: uuid.UUID
) -> dict[str, str]:
    sig = await signature_service.get_signature(db, signature_id, tenant_id)
    if not sig:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Signature not found")
    # In production: render template with test user data via template_renderer
    return {"html": sig.html_template, "signature_id": str(sig.id)}
