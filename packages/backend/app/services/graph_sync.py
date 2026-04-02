import logging
import uuid
from datetime import UTC, datetime

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tenant import Tenant
from app.models.user_attribute import UserAttribute

logger = logging.getLogger("nexo.graph_sync")

GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"
GRAPH_USER_FIELDS = (
    "id,displayName,givenName,surname,jobTitle,department,"
    "mail,mobilePhone,businessPhones,officeLocation,"
    "city,country,postalCode,streetAddress"
)


async def get_graph_token(tenant: Tenant) -> str | None:
    """
    Acquire an access token for Microsoft Graph API using client credentials flow.
    Uses the tenant's stored OAuth credentials.
    """
    from app.services.token_store import get_decrypted_token

    stored = get_decrypted_token(tenant.oauth_token)
    if not stored:
        logger.warning("No OAuth token stored for tenant %s", tenant.id)
        return None

    token_url = f"https://login.microsoftonline.com/{tenant.m365_tenant_id}/oauth2/v2.0/token"

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                token_url,
                data={
                    "grant_type": "client_credentials",
                    "client_id": stored.get("client_id", ""),
                    "client_secret": stored.get("client_secret", ""),
                    "scope": "https://graph.microsoft.com/.default",
                },
            )
            if response.status_code == 200:
                return response.json().get("access_token")
            else:
                logger.error(
                    "Token acquisition failed for tenant %s: %d %s",
                    tenant.id, response.status_code, response.text,
                )
                return None
        except httpx.HTTPError as e:
            logger.error("Token request failed for tenant %s: %s", tenant.id, e)
            return None


async def fetch_users_from_graph(access_token: str) -> list[dict]:
    """Fetch all users from Microsoft Graph API with pagination."""
    users: list[dict] = []
    url = f"{GRAPH_BASE_URL}/users?$select={GRAPH_USER_FIELDS}&$top=999"

    async with httpx.AsyncClient(timeout=60.0) as client:
        while url:
            response = await client.get(
                url,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if response.status_code != 200:
                logger.error("Graph API returned %d: %s", response.status_code, response.text)
                break

            data = response.json()
            users.extend(data.get("value", []))
            url = data.get("@odata.nextLink")

    return users


async def fetch_user_photo_url(access_token: str, user_id: str) -> str | None:
    """
    Fetch user photo metadata from Graph API.
    In production, download the photo and upload to CDN/S3, return the CDN URL.
    For now, returns the Graph API photo URL.
    """
    url = f"{GRAPH_BASE_URL}/users/{user_id}/photo"
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            url,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        if response.status_code == 200:
            # In production: download photo/$value, upload to CDN, return CDN URL
            return f"{GRAPH_BASE_URL}/users/{user_id}/photo/$value"
    return None


async def sync_tenant_users(db: AsyncSession, tenant: Tenant) -> dict[str, int]:
    """
    Synchronize all users from Entra ID (Microsoft Graph) into the local cache.

    Logic:
    - Fetch all users from Graph API
    - Upsert into user_attributes table
    - Preserve custom attributes and manually overridden values
    - Track sync timestamp

    Returns stats: {"synced": N, "created": N, "updated": N, "errors": N}
    """
    stats = {"synced": 0, "created": 0, "updated": 0, "errors": 0}

    access_token = await get_graph_token(tenant)
    if not access_token:
        logger.error("Cannot sync tenant %s: no access token", tenant.id)
        return stats

    try:
        graph_users = await fetch_users_from_graph(access_token)
    except Exception:
        logger.exception("Failed to fetch users from Graph for tenant %s", tenant.id)
        return stats

    logger.info("Fetched %d users from Graph for tenant %s", len(graph_users), tenant.id)

    for graph_user in graph_users:
        try:
            entra_id = graph_user.get("id", "")
            email = (graph_user.get("mail") or "").lower()

            if not email:
                continue

            # Check if user already exists
            result = await db.execute(
                select(UserAttribute).where(
                    UserAttribute.tenant_id == tenant.id,
                    UserAttribute.user_id == entra_id,
                )
            )
            existing = result.scalar_one_or_none()

            phones = graph_user.get("businessPhones", [])
            phone = phones[0] if phones else None

            entra_data = {
                "display_name": graph_user.get("displayName"),
                "given_name": graph_user.get("givenName"),
                "surname": graph_user.get("surname"),
                "job_title": graph_user.get("jobTitle"),
                "department": graph_user.get("department"),
                "phone": phone,
                "mobile": graph_user.get("mobilePhone"),
                "company": graph_user.get("officeLocation"),
                "city": graph_user.get("city"),
                "country": graph_user.get("country"),
            }

            if existing:
                # Only update fields that haven't been manually overridden
                if not existing.overridden:
                    for field, value in entra_data.items():
                        setattr(existing, field, value)
                existing.email = email
                existing.last_synced_at = datetime.now(UTC)
                stats["updated"] += 1
            else:
                new_user = UserAttribute(
                    tenant_id=tenant.id,
                    user_id=entra_id,
                    email=email,
                    **entra_data,
                    custom_attrs={},
                    overridden=False,
                    last_synced_at=datetime.now(UTC),
                )
                db.add(new_user)
                stats["created"] += 1

            stats["synced"] += 1

        except Exception:
            logger.exception("Error syncing user %s for tenant %s", graph_user.get("id"), tenant.id)
            stats["errors"] += 1

    await db.flush()
    logger.info(
        "Sync completed for tenant %s: %d synced, %d created, %d updated, %d errors",
        tenant.id, stats["synced"], stats["created"], stats["updated"], stats["errors"],
    )
    return stats


async def sync_all_tenants(db: AsyncSession) -> dict[str, dict[str, int]]:
    """Run sync for all active tenants."""
    result = await db.execute(
        select(Tenant).where(Tenant.status == "active")
    )
    tenants = list(result.scalars().all())

    all_stats: dict[str, dict[str, int]] = {}
    for tenant in tenants:
        logger.info("Starting sync for tenant %s (%s)", tenant.name, tenant.id)
        stats = await sync_tenant_users(db, tenant)
        all_stats[str(tenant.id)] = stats

    return all_stats


async def sync_single_tenant(db: AsyncSession, tenant_id: uuid.UUID) -> dict[str, int]:
    """Run sync for a specific tenant."""
    tenant = await db.get(Tenant, tenant_id)
    if not tenant:
        return {"error": 1}
    return await sync_tenant_users(db, tenant)
