import uuid

from fastapi import APIRouter, HTTPException, Query, status

from app.core.deps import CurrentUser, DbSession
from app.services.rule_engine import evaluate_rules
from app.services.template_renderer import render_signature

router = APIRouter()


@router.get("/signature")
async def get_addin_signature(
    db: DbSession,
    user: CurrentUser,
    recipient_type: str = Query(default="external", pattern="^(internal|external)$"),
    mode: str = Query(default="new", pattern="^(new|reply|forward)$"),
) -> dict[str, str]:
    """
    Add-in endpoint: returns the rendered HTML signature for the current user.
    Called by the Outlook Add-in on compose events.

    This endpoint must be fast (< 200ms) – uses cached Entra data.
    """
    tenant_id = uuid.UUID(user.tenant_id)
    user_email = user.sub  # User email is stored as the JWT subject

    # Evaluate rules with recipient type context
    signature_id = await evaluate_rules(
        db=db,
        tenant_id=tenant_id,
        sender_email=user_email,
        recipients=[],  # Add-in doesn't pass specific recipients for initial load
        message_type=mode,
    )

    if not signature_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No signature found for this user",
        )

    rendered = await render_signature(
        db=db,
        signature_id=signature_id,
        user_email=user_email,
        tenant_id=tenant_id,
    )

    if not rendered:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Signature template not found",
        )

    html, _ = rendered

    return {
        "html": html,
        "signature_id": str(signature_id),
    }
