import logging
import re
import uuid

from jinja2 import BaseLoader, Environment, TemplateSyntaxError
from premailer import transform
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.signature import Signature
from app.models.user_attribute import UserAttribute

logger = logging.getLogger("nexo.template_renderer")

# Jinja2 environment with custom delimiters that work alongside HTML
_jinja_env = Environment(
    loader=BaseLoader(),
    autoescape=False,
    variable_start_string="{{",
    variable_end_string="}}",
    block_start_string="{%",
    block_end_string="%}",
    comment_start_string="{#",
    comment_end_string="#}",
)


def _build_template_context(user: UserAttribute) -> dict[str, str]:
    """Build the Jinja2 context dict from a user's attributes."""
    ctx: dict[str, str] = {
        "firstName": user.given_name or "",
        "lastName": user.surname or "",
        "displayName": user.display_name or "",
        "jobTitle": user.job_title or "",
        "department": user.department or "",
        "company": user.company or "",
        "email": user.email or "",
        "phone": user.phone or "",
        "mobile": user.mobile or "",
        "street": "",  # Not a direct field, from custom or will be added
        "city": user.city or "",
        "country": user.country or "",
        "postalCode": "",  # Will be added with address fields
        "photoUrl": user.photo_url or "",
        "photo_url": user.photo_url or "",
    }

    # Merge custom attributes as custom_FIELDNAME
    if user.custom_attrs:
        for key, value in user.custom_attrs.items():
            ctx[f"custom_{key}"] = str(value) if value else ""

    return ctx


async def render_signature(
    db: AsyncSession,
    signature_id: uuid.UUID,
    user_email: str,
    tenant_id: uuid.UUID,
) -> tuple[str, str] | None:
    """
    Render a signature template with user-specific data.

    Returns (html, plain_text) or None if signature/user not found.
    """
    from sqlalchemy import select

    # Load signature template
    result = await db.execute(
        select(Signature).where(Signature.id == signature_id, Signature.tenant_id == tenant_id)
    )
    signature = result.scalar_one_or_none()
    if not signature:
        logger.warning("Signature %s not found for tenant %s", signature_id, tenant_id)
        return None

    # Load user attributes
    user_result = await db.execute(
        select(UserAttribute).where(
            UserAttribute.tenant_id == tenant_id,
            UserAttribute.email == user_email.lower(),
        )
    )
    user = user_result.scalar_one_or_none()
    if not user:
        logger.warning("User %s not found in tenant %s – rendering with empty values", user_email, tenant_id)
        # Render with empty context for preview purposes
        user = UserAttribute(email=user_email)

    context = _build_template_context(user)
    html = _render_template(signature.html_template, context)

    # CSS inlining for Outlook compatibility
    try:
        html = transform(html, remove_classes=False)
    except Exception:
        logger.warning("CSS inlining failed – using raw HTML")

    # Generate plain text version
    plain_text = _html_to_plain(html)

    return html, plain_text


def render_preview(html_template: str, context: dict[str, str]) -> str:
    """Render a template with provided context (for preview in admin UI)."""
    html = _render_template(html_template, context)
    try:
        return transform(html, remove_classes=False)
    except Exception:
        return html


def _render_template(template_str: str, context: dict[str, str]) -> str:
    """Render a Jinja2 template string with the given context."""
    try:
        template = _jinja_env.from_string(template_str)
        return template.render(**context)
    except TemplateSyntaxError as e:
        logger.error("Template syntax error at line %d: %s", e.lineno, e.message)
        return template_str


def _html_to_plain(html: str) -> str:
    """Simple HTML to plain text conversion for signature fallback."""
    text = re.sub(r"<br\s*/?>", "\n", html, flags=re.IGNORECASE)
    text = re.sub(r"<p[^>]*>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</p>", "", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"&amp;", "&", text)
    text = re.sub(r"&lt;", "<", text)
    text = re.sub(r"&gt;", ">", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
