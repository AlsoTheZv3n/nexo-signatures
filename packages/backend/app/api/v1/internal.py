import uuid

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select

from app.core.deps import DbSession
from app.models.tenant import Tenant
from app.services.rule_engine import evaluate_rules
from app.services.template_renderer import render_signature

router = APIRouter()


@router.get("/tenant/{subdomain}")
async def get_tenant_by_subdomain(db: DbSession, subdomain: str) -> dict:
    """
    Internal endpoint for SMTP relay: look up tenant config by subdomain.
    No auth required (service-to-service, internal network only).
    """
    result = await db.execute(
        select(Tenant).where(Tenant.subdomain == subdomain, Tenant.status == "active")
    )
    tenant = result.scalar_one_or_none()
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")

    return {
        "id": str(tenant.id),
        "name": tenant.name,
        "m365_tenant_id": tenant.m365_tenant_id,
        "subdomain": tenant.subdomain,
        "mode": tenant.mode,
    }


@router.get("/signature")
async def get_signature_for_relay(
    db: DbSession,
    tenant_id: str = Query(...),
    sender_email: str = Query(...),
    recipient_emails: str = Query(...),
    message_type: str = Query(default="new"),
) -> dict:
    """
    Internal endpoint for SMTP relay: get rendered signature for a mail.
    Runs the rule engine and template renderer.
    """
    tid = uuid.UUID(tenant_id)
    recipients = [r.strip() for r in recipient_emails.split(",") if r.strip()]

    # 1. Evaluate rules to find matching signature
    signature_id = await evaluate_rules(
        db=db,
        tenant_id=tid,
        sender_email=sender_email,
        recipients=recipients,
        message_type=message_type,
    )

    if not signature_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No matching rule/signature found",
        )

    # 2. Render the signature template with sender's user data
    rendered = await render_signature(
        db=db,
        signature_id=signature_id,
        user_email=sender_email,
        tenant_id=tid,
    )

    if not rendered:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Signature template not found",
        )

    html, plain_text = rendered

    return {
        "html": html,
        "plain_text": plain_text,
        "signature_id": str(signature_id),
    }
