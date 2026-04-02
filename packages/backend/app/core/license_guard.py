import uuid
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.license import License

GRACE_PERIOD_DAYS = 7

PLAN_FEATURES: dict[str, dict[str, bool]] = {
    "starter": {
        "custom_attributes": False,
        "csv_import": False,
        "rule_scheduler": False,
        "max_rules": 3,
        "max_signatures": 2,
    },
    "business": {
        "custom_attributes": True,
        "csv_import": True,
        "rule_scheduler": True,
        "max_rules": 50,
        "max_signatures": 20,
    },
    "enterprise": {
        "custom_attributes": True,
        "csv_import": True,
        "rule_scheduler": True,
        "max_rules": 999,
        "max_signatures": 999,
    },
}


async def check_license_active(db: AsyncSession, tenant_id: uuid.UUID) -> License:
    """
    Verify the tenant has an active, non-expired license.
    Raises HTTP 403 if license is invalid.
    Allows a 7-day grace period after expiry.
    """
    result = await db.execute(
        select(License)
        .where(License.tenant_id == tenant_id)
        .order_by(License.created_at.desc())
        .limit(1)
    )
    lic = result.scalar_one_or_none()

    if not lic:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No active license found for this tenant",
        )

    now = datetime.now(UTC)

    if lic.valid_until:
        grace_deadline = lic.valid_until + timedelta(days=GRACE_PERIOD_DAYS)
        if now > grace_deadline:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="License expired. Please renew your subscription.",
            )

    return lic


async def check_user_limit(db: AsyncSession, tenant_id: uuid.UUID) -> bool:
    """Check if tenant is within their user license limit."""
    result = await db.execute(
        select(License)
        .where(License.tenant_id == tenant_id)
        .order_by(License.created_at.desc())
        .limit(1)
    )
    lic = result.scalar_one_or_none()

    if not lic:
        return False

    if lic.user_limit > 0 and lic.used_count >= lic.user_limit:
        return False

    return True


def get_plan_features(plan: str) -> dict:
    """Get feature flags for a given plan."""
    return PLAN_FEATURES.get(plan, PLAN_FEATURES["starter"])


def check_feature(plan: str, feature: str) -> bool:
    """Check if a specific feature is available in the plan."""
    features = get_plan_features(plan)
    return bool(features.get(feature, False))
