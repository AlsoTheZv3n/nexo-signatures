import logging
import time

import httpx

from src.config import config

logger = logging.getLogger("nexo.smtp.tenant_router")

# In-memory cache: subdomain -> (tenant_config, timestamp)
_cache: dict[str, tuple[dict, float]] = {}
CACHE_TTL_SECONDS = 300  # 5 minutes


def extract_subdomain(hostname: str) -> str | None:
    """
    Extract tenant subdomain from SMTP hostname.
    E.g. 'abc123.smtp.nexo.ch' -> 'abc123'
    """
    parts = hostname.lower().strip().split(".")
    if len(parts) >= 4 and parts[-3] == "smtp":
        return parts[0]
    # Fallback: just take the first part if it looks like a subdomain
    if len(parts) >= 3:
        return parts[0]
    return None


async def get_tenant_config(subdomain: str) -> dict | None:
    """
    Look up tenant config from backend by subdomain.
    Uses in-memory cache with 5 min TTL.
    """
    now = time.time()

    # Check cache
    if subdomain in _cache:
        cached_config, cached_at = _cache[subdomain]
        if now - cached_at < CACHE_TTL_SECONDS:
            logger.debug("Tenant cache hit for subdomain '%s'", subdomain)
            return cached_config

    # Fetch from backend
    url = f"{config.backend_url}/internal/tenant/{subdomain}"
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url)
            if response.status_code == 200:
                tenant_config = response.json()
                _cache[subdomain] = (tenant_config, now)
                logger.info("Tenant config loaded for subdomain '%s': tenant_id=%s", subdomain, tenant_config.get("id"))
                return tenant_config
            elif response.status_code == 404:
                logger.warning("No tenant found for subdomain '%s'", subdomain)
                return None
            else:
                logger.error("Backend returned %d for subdomain '%s'", response.status_code, subdomain)
                return None
    except httpx.HTTPError as e:
        logger.error("Failed to fetch tenant config for '%s': %s", subdomain, e)
        return None


def invalidate_cache(subdomain: str | None = None) -> None:
    """Invalidate cache for a specific subdomain or all."""
    if subdomain:
        _cache.pop(subdomain, None)
    else:
        _cache.clear()
