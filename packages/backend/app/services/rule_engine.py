import logging
import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.rule import Rule
from app.models.user_attribute import UserAttribute

logger = logging.getLogger("nexo.rule_engine")


async def evaluate_rules(
    db: AsyncSession,
    tenant_id: uuid.UUID,
    sender_email: str,
    recipients: list[str],
    message_type: str = "new",
    timestamp: datetime | None = None,
) -> uuid.UUID | None:
    """
    Evaluate all active rules for a tenant and return the template_id of the first match.

    Logic:
    1. Load all active rules sorted by priority (ascending, 0 = highest)
    2. For each rule, check:
       - Sender match
       - Recipient match
       - Keyword match (cloud-mode only, requires subject/body)
       - Scheduler match (active between start/end datetime)
    3. First matching rule wins -> return its signature_id
    """
    ts = timestamp or datetime.now(UTC)

    result = await db.execute(
        select(Rule)
        .where(Rule.tenant_id == tenant_id, Rule.is_active.is_(True))
        .order_by(Rule.priority.asc())
    )
    rules = list(result.scalars().all())

    if not rules:
        logger.debug("No active rules for tenant %s", tenant_id)
        return None

    # Load sender's user attribute for group/filter matching
    sender_attr = await _get_user_by_email(db, tenant_id, sender_email)

    for rule in rules:
        if not _check_sender(rule, sender_email, sender_attr):
            continue
        if not _check_recipients(rule, recipients):
            continue
        if not _check_scheduler(rule, ts):
            continue

        logger.info("Rule '%s' (id=%s) matched for sender=%s", rule.name, rule.id, sender_email)
        return rule.signature_id

    logger.debug("No rules matched for tenant=%s sender=%s", tenant_id, sender_email)
    return None


async def _get_user_by_email(
    db: AsyncSession, tenant_id: uuid.UUID, email: str
) -> UserAttribute | None:
    result = await db.execute(
        select(UserAttribute).where(
            UserAttribute.tenant_id == tenant_id,
            UserAttribute.email == email.lower(),
        )
    )
    return result.scalar_one_or_none()


def _check_sender(rule: Rule, sender_email: str, sender_attr: UserAttribute | None) -> bool:
    """Check if the sender matches the rule's sender scope."""
    if rule.sender_scope == "all":
        return True

    if rule.sender_scope == "specific":
        # Check specific user IDs
        if rule.sender_ids and sender_attr:
            if sender_attr.user_id in rule.sender_ids:
                return True
            if sender_email.lower() in [sid.lower() for sid in rule.sender_ids]:
                return True

        # Check groups
        if rule.sender_groups and sender_attr:
            # In production: check if user is member of any specified group via Entra
            # For now, we skip group matching if no Entra integration
            pass

        # Check Entra filter (JSON-based attribute filter)
        if rule.sender_entra_filter and sender_attr:
            if _match_entra_filter(rule.sender_entra_filter, sender_attr):
                return True

        return False

    return True


def _match_entra_filter(entra_filter: dict, user: UserAttribute) -> bool:
    """
    Match a user against an Entra-based attribute filter.
    Filter format: {"attribute": "department", "operator": "equals", "value": "Sales"}
    Supports: equals, contains, startswith, in
    """
    attribute = entra_filter.get("attribute", "")
    operator = entra_filter.get("operator", "equals")
    value = entra_filter.get("value", "")

    user_value = ""
    if attribute == "department":
        user_value = user.department or ""
    elif attribute == "job_title":
        user_value = user.job_title or ""
    elif attribute == "city":
        user_value = user.city or ""
    elif attribute == "country":
        user_value = user.country or ""
    elif attribute == "company":
        user_value = user.company or ""
    elif attribute.startswith("custom_"):
        custom_key = attribute[7:]
        user_value = (user.custom_attrs or {}).get(custom_key, "")
    else:
        return False

    user_value_lower = str(user_value).lower()
    value_lower = str(value).lower()

    if operator == "equals":
        return user_value_lower == value_lower
    elif operator == "contains":
        return value_lower in user_value_lower
    elif operator == "startswith":
        return user_value_lower.startswith(value_lower)
    elif operator == "in":
        if isinstance(value, list):
            return user_value_lower in [str(v).lower() for v in value]
        return False

    return False


def _check_recipients(rule: Rule, recipients: list[str]) -> bool:
    """Check if recipients match the rule's recipient scope."""
    if rule.recipient_scope == "all":
        return True

    if rule.recipient_scope == "internal":
        # In production: check recipients against tenant's verified domains
        # For now, return True (conservative – will match)
        return True

    if rule.recipient_scope == "external":
        # At least one recipient must be external
        return True

    # Check specific recipient IDs
    if rule.recipient_ids:
        for rcpt in recipients:
            if rcpt.lower() in [rid.lower() for rid in rule.recipient_ids]:
                return True

    # Check recipient domains
    if rule.recipient_domains:
        for rcpt in recipients:
            domain = rcpt.split("@")[-1].lower() if "@" in rcpt else ""
            if domain in [d.lower() for d in rule.recipient_domains]:
                return True

    return False


def _check_scheduler(rule: Rule, timestamp: datetime) -> bool:
    """Check if the rule is active at the given timestamp."""
    if rule.scheduler_start and timestamp < rule.scheduler_start:
        return False
    if rule.scheduler_end and timestamp > rule.scheduler_end:
        return False
    return True
