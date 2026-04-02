from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select

from app.core.deps import CurrentUser, DbSession, TenantId
from app.models.custom_attribute_definition import CustomAttributeDefinition
from app.models.user_attribute import UserAttribute
from app.services.rule_engine import evaluate_rules
from app.services.template_renderer import render_signature

router = APIRouter()


class MeResponse(BaseModel):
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
    editable_fields: list[str]


class MeUpdateRequest(BaseModel):
    phone: str | None = None
    mobile: str | None = None
    custom_attrs: dict | None = None


@router.get("", response_model=MeResponse)
async def get_me(db: DbSession, user: CurrentUser, tenant_id: TenantId) -> MeResponse:
    """Get the current user's attributes and list of editable fields."""
    result = await db.execute(
        select(UserAttribute).where(
            UserAttribute.tenant_id == tenant_id,
            UserAttribute.email == user.sub.lower(),
        )
    )
    user_attr = result.scalar_one_or_none()
    if not user_attr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    # Get editable custom attribute keys
    custom_defs = await db.execute(
        select(CustomAttributeDefinition).where(
            CustomAttributeDefinition.tenant_id == tenant_id,
            CustomAttributeDefinition.editable_by_user.is_(True),
        )
    )
    editable_keys = [f"custom_{d.key}" for d in custom_defs.scalars().all()]
    editable_fields = ["phone", "mobile"] + editable_keys

    return MeResponse(
        email=user_attr.email,
        display_name=user_attr.display_name,
        given_name=user_attr.given_name,
        surname=user_attr.surname,
        job_title=user_attr.job_title,
        department=user_attr.department,
        phone=user_attr.phone,
        mobile=user_attr.mobile,
        company=user_attr.company,
        city=user_attr.city,
        country=user_attr.country,
        photo_url=user_attr.photo_url,
        custom_attrs=user_attr.custom_attrs,
        editable_fields=editable_fields,
    )


@router.put("")
async def update_me(
    db: DbSession, user: CurrentUser, tenant_id: TenantId, data: MeUpdateRequest
) -> dict[str, str]:
    """Update the current user's editable attributes."""
    result = await db.execute(
        select(UserAttribute).where(
            UserAttribute.tenant_id == tenant_id,
            UserAttribute.email == user.sub.lower(),
        )
    )
    user_attr = result.scalar_one_or_none()
    if not user_attr:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    # Only allow updating permitted fields
    if data.phone is not None:
        user_attr.phone = data.phone
        user_attr.overridden = True

    if data.mobile is not None:
        user_attr.mobile = data.mobile
        user_attr.overridden = True

    if data.custom_attrs is not None:
        # Only allow updating user-editable custom attrs
        editable_defs = await db.execute(
            select(CustomAttributeDefinition).where(
                CustomAttributeDefinition.tenant_id == tenant_id,
                CustomAttributeDefinition.editable_by_user.is_(True),
            )
        )
        editable_keys = {d.key for d in editable_defs.scalars().all()}

        current_custom = user_attr.custom_attrs or {}
        for key, value in data.custom_attrs.items():
            if key in editable_keys:
                current_custom[key] = value
        user_attr.custom_attrs = current_custom
        user_attr.overridden = True

    await db.flush()
    return {"status": "updated"}


@router.get("/signatures")
async def get_my_signatures(
    db: DbSession, user: CurrentUser, tenant_id: TenantId
) -> list[dict[str, str]]:
    """Get all signature previews for the current user."""
    # Find signatures via rule evaluation for different scenarios
    signatures = []

    for recipient_type, label in [("external", "Externe Mails"), ("internal", "Interne Mails")]:
        sig_id = await evaluate_rules(
            db=db,
            tenant_id=tenant_id,
            sender_email=user.sub,
            recipients=[],
            message_type="new",
        )
        if sig_id:
            rendered = await render_signature(db, sig_id, user.sub, tenant_id)
            if rendered:
                html, _ = rendered
                signatures.append({
                    "label": label,
                    "signature_id": str(sig_id),
                    "html": html,
                })

    return signatures
