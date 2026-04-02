import csv
import io
import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import CurrentUser, DbSession, TenantId
from app.models.custom_attribute_definition import CustomAttributeDefinition
from app.models.user_attribute import UserAttribute
from app.services.graph_sync import sync_single_tenant

router = APIRouter()


# --- User Attributes ---

class UserAttributeResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    user_id: str
    email: str
    display_name: str | None
    given_name: str | None
    surname: str | None
    job_title: str | None
    department: str | None
    phone: str | None
    mobile: str | None
    company: str | None
    city: str | None
    country: str | None
    photo_url: str | None
    custom_attrs: dict | None
    overridden: bool
    last_synced_at: datetime | None


class UserAttributeUpdate(BaseModel):
    display_name: str | None = None
    given_name: str | None = None
    surname: str | None = None
    job_title: str | None = None
    department: str | None = None
    phone: str | None = None
    mobile: str | None = None
    company: str | None = None
    city: str | None = None
    country: str | None = None
    custom_attrs: dict | None = None


@router.get("", response_model=list[UserAttributeResponse])
async def list_attributes(db: DbSession, _user: CurrentUser, tenant_id: TenantId) -> list[UserAttributeResponse]:
    result = await db.execute(
        select(UserAttribute)
        .where(UserAttribute.tenant_id == tenant_id)
        .order_by(UserAttribute.display_name.asc())
    )
    return [UserAttributeResponse.model_validate(u) for u in result.scalars().all()]


@router.put("/{user_id}")
async def update_user_attribute(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, user_id: str, data: UserAttributeUpdate
) -> dict[str, str]:
    result = await db.execute(
        select(UserAttribute).where(
            UserAttribute.tenant_id == tenant_id,
            UserAttribute.user_id == user_id,
        )
    )
    user_attr = result.scalar_one_or_none()
    if not user_attr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        if field == "custom_attrs" and value is not None:
            current = user_attr.custom_attrs or {}
            current.update(value)
            user_attr.custom_attrs = current
        else:
            setattr(user_attr, field, value)

    user_attr.overridden = True
    await db.flush()
    return {"status": "updated"}


# --- Sync ---

@router.post("/sync")
async def trigger_sync(db: DbSession, _user: CurrentUser, tenant_id: TenantId) -> dict:
    stats = await sync_single_tenant(db, tenant_id)
    return {"status": "sync_completed", "stats": stats}


# --- CSV Import / Export ---

@router.get("/export")
async def export_csv(db: DbSession, _user: CurrentUser, tenant_id: TenantId) -> StreamingResponse:
    result = await db.execute(
        select(UserAttribute).where(UserAttribute.tenant_id == tenant_id).order_by(UserAttribute.display_name)
    )
    users = list(result.scalars().all())

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["email", "display_name", "given_name", "surname", "job_title", "department", "phone", "mobile", "company", "city", "country"])
    for u in users:
        writer.writerow([u.email, u.display_name, u.given_name, u.surname, u.job_title, u.department, u.phone, u.mobile, u.company, u.city, u.country])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=nexo-attributes-export.csv"},
    )


@router.post("/import")
async def import_csv(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, file: UploadFile
) -> dict[str, int]:
    content = await file.read()
    reader = csv.DictReader(io.StringIO(content.decode("utf-8")))

    imported = 0
    for row in reader:
        email = row.get("email", "").lower().strip()
        if not email:
            continue

        result = await db.execute(
            select(UserAttribute).where(
                UserAttribute.tenant_id == tenant_id,
                UserAttribute.email == email,
            )
        )
        user_attr = result.scalar_one_or_none()

        if user_attr:
            for field in ["display_name", "given_name", "surname", "job_title", "department", "phone", "mobile", "company", "city", "country"]:
                value = row.get(field, "").strip()
                if value:
                    setattr(user_attr, field, value)
            user_attr.overridden = True
            imported += 1

    await db.flush()
    return {"imported": imported}


# --- Custom Attribute Definitions ---

class CustomAttrCreate(BaseModel):
    key: str
    label: str
    editable_by_user: bool = False


class CustomAttrResponse(BaseModel):
    model_config = {"from_attributes": True}
    id: uuid.UUID
    key: str
    label: str
    editable_by_user: bool


@router.get("/custom", response_model=list[CustomAttrResponse])
async def list_custom_attributes(db: DbSession, _user: CurrentUser, tenant_id: TenantId) -> list[CustomAttrResponse]:
    result = await db.execute(
        select(CustomAttributeDefinition).where(CustomAttributeDefinition.tenant_id == tenant_id)
    )
    return [CustomAttrResponse.model_validate(d) for d in result.scalars().all()]


@router.post("/custom", response_model=CustomAttrResponse, status_code=status.HTTP_201_CREATED)
async def create_custom_attribute(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, data: CustomAttrCreate
) -> CustomAttrResponse:
    defn = CustomAttributeDefinition(tenant_id=tenant_id, **data.model_dump())
    db.add(defn)
    await db.flush()
    await db.refresh(defn)
    return CustomAttrResponse.model_validate(defn)


@router.delete("/custom/{attr_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_custom_attribute(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, attr_id: uuid.UUID
) -> None:
    result = await db.execute(
        select(CustomAttributeDefinition).where(
            CustomAttributeDefinition.id == attr_id,
            CustomAttributeDefinition.tenant_id == tenant_id,
        )
    )
    defn = result.scalar_one_or_none()
    if not defn:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Custom attribute not found")
    await db.delete(defn)
    await db.flush()
