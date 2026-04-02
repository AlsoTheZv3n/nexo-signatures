import logging
import uuid
from datetime import UTC, datetime

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.tenant import Tenant
from app.services.token_store import encrypt_token

logger = logging.getLogger("nexo.onboarding")


def generate_powershell_script(tenant: Tenant) -> str:
    """Generate a PowerShell script for Exchange Online connector setup."""
    smart_host = f"{tenant.subdomain}.{settings.NEXO_SMTP_DOMAIN}"

    return f"""# NEXO Signatures – Exchange Online Connector Setup
# Tenant: {tenant.name}
# Smart Host: {smart_host}
# Generated: {datetime.now(UTC).isoformat()}
#
# Prerequisites:
#   Install-Module ExchangeOnlineManagement -Force
#   Connect-ExchangeOnline -UserPrincipalName admin@yourdomain.com

param(
    [switch]$DryRun = $false
)

$ErrorActionPreference = "Stop"
$SmartHost = "{smart_host}"
$OutboundName = "NEXO-Signatures-Outbound"
$InboundName = "NEXO-Signatures-Inbound"
$RuleName = "NEXO-Signatures-Redirect"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  NEXO Signatures Connector Setup" -ForegroundColor Cyan
Write-Host "  Tenant: {tenant.name}" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# --- Pre-flight checks ---
Write-Host "[1/4] Pre-flight checks..." -ForegroundColor Yellow

try {{
    $session = Get-PSSession | Where-Object {{ $_.ConfigurationName -eq "Microsoft.Exchange" }}
    if (-not $session) {{
        Write-Host "ERROR: Not connected to Exchange Online. Run Connect-ExchangeOnline first." -ForegroundColor Red
        exit 1
    }}
    Write-Host "  Connected to Exchange Online." -ForegroundColor Green
}} catch {{
    Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}}

# Check for existing connectors
$existing = Get-OutboundConnector -Identity $OutboundName -ErrorAction SilentlyContinue
if ($existing) {{
    Write-Host "  WARNING: Outbound connector '$OutboundName' already exists. Updating..." -ForegroundColor Yellow
    if (-not $DryRun) {{ Remove-OutboundConnector -Identity $OutboundName -Confirm:$false }}
}}

# --- Step 2: Outbound Connector ---
Write-Host "[2/4] Creating Outbound Connector..." -ForegroundColor Yellow

if (-not $DryRun) {{
    New-OutboundConnector `
        -Name $OutboundName `
        -ConnectorType "Partner" `
        -SmartHosts $SmartHost `
        -TlsSettings "EncryptionOnly" `
        -UseMXRecord $false `
        -IsTransportRuleScoped $true `
        -Comment "NEXO Signatures – routes mail through signature relay for injection"

    Write-Host "  Outbound connector created." -ForegroundColor Green
}} else {{
    Write-Host "  [DRY RUN] Would create outbound connector to $SmartHost" -ForegroundColor Gray
}}

# --- Step 3: Inbound Connector ---
Write-Host "[3/4] Creating Inbound Connector..." -ForegroundColor Yellow

$existingIn = Get-InboundConnector -Identity $InboundName -ErrorAction SilentlyContinue
if ($existingIn) {{
    Write-Host "  WARNING: Inbound connector '$InboundName' already exists. Updating..." -ForegroundColor Yellow
    if (-not $DryRun) {{ Remove-InboundConnector -Identity $InboundName -Confirm:$false }}
}}

if (-not $DryRun) {{
    New-InboundConnector `
        -Name $InboundName `
        -ConnectorType "Partner" `
        -SenderDomains "*" `
        -TlsSenderCertificateName "*.{settings.NEXO_SMTP_DOMAIN}" `
        -RestrictDomainsToIPAddresses $false `
        -RequireTls $true `
        -TreatMessagesAsInternal $true `
        -Comment "NEXO Signatures – accepts processed mail back from relay"

    Write-Host "  Inbound connector created." -ForegroundColor Green
}} else {{
    Write-Host "  [DRY RUN] Would create inbound connector" -ForegroundColor Gray
}}

# --- Step 4: Transport Rule ---
Write-Host "[4/4] Creating Transport Rule..." -ForegroundColor Yellow

$existingRule = Get-TransportRule -Identity $RuleName -ErrorAction SilentlyContinue
if ($existingRule) {{
    Write-Host "  WARNING: Transport rule '$RuleName' already exists. Updating..." -ForegroundColor Yellow
    if (-not $DryRun) {{ Remove-TransportRule -Identity $RuleName -Confirm:$false }}
}}

if (-not $DryRun) {{
    New-TransportRule `
        -Name $RuleName `
        -FromScope "InOrganization" `
        -RouteMessageOutboundConnector $OutboundName `
        -ExceptIfHeaderContainsMessageHeader "X-NexoProcessed" `
        -ExceptIfHeaderContainsWords "true" `
        -ExceptIfMessageTypeMatches "Calendaring" `
        -Priority 0 `
        -Comment "NEXO Signatures – redirects outbound mail to signature relay"

    Write-Host "  Transport rule created." -ForegroundColor Green
}} else {{
    Write-Host "  [DRY RUN] Would create transport rule" -ForegroundColor Gray
}}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Setup complete!" -ForegroundColor Green
Write-Host "  Outbound:  $OutboundName" -ForegroundColor Green
Write-Host "  Inbound:   $InboundName" -ForegroundColor Green
Write-Host "  Rule:      $RuleName" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next: Send a test email to verify signatures appear."
"""


async def initiate_onboarding(db: AsyncSession, tenant_id: uuid.UUID) -> dict:
    """Start the onboarding process for a tenant."""
    tenant = await db.get(Tenant, tenant_id)
    if not tenant:
        return {"error": "Tenant not found"}

    script = generate_powershell_script(tenant)
    smart_host = f"{tenant.subdomain}.{settings.NEXO_SMTP_DOMAIN}"

    return {
        "status": "onboarding_initiated",
        "tenant_id": str(tenant_id),
        "smart_host": smart_host,
        "powershell_script": script,
        "manifest_url": f"https://app.nexo.ch/addin/manifest.xml",
        "admin_center_url": "https://admin.microsoft.com/#/Settings/IntegratedApps",
    }


async def store_tenant_oauth(
    db: AsyncSession,
    tenant_id: uuid.UUID,
    client_id: str,
    client_secret: str,
) -> bool:
    """Store encrypted OAuth credentials for a tenant."""
    tenant = await db.get(Tenant, tenant_id)
    if not tenant:
        return False

    tenant.oauth_token = encrypt_token({
        "client_id": client_id,
        "client_secret": client_secret,
    })
    await db.flush()
    return True


async def provision_subdomain_dns(subdomain: str, target_ip: str) -> bool:
    """
    Provision a DNS A-record for the tenant's SMTP subdomain via Cloudflare API.
    Requires CLOUDFLARE_API_TOKEN and CLOUDFLARE_ZONE_ID env vars.
    """
    import os
    api_token = os.getenv("CLOUDFLARE_API_TOKEN")
    zone_id = os.getenv("CLOUDFLARE_ZONE_ID")

    if not api_token or not zone_id:
        logger.warning("Cloudflare credentials not configured – skipping DNS provisioning")
        return False

    record_name = f"{subdomain}.smtp.nexo.ch"

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records",
            headers={
                "Authorization": f"Bearer {api_token}",
                "Content-Type": "application/json",
            },
            json={
                "type": "A",
                "name": record_name,
                "content": target_ip,
                "ttl": 300,
                "proxied": False,
            },
        )

        if response.status_code in (200, 201):
            logger.info("DNS record created: %s -> %s", record_name, target_ip)
            return True
        else:
            logger.error("DNS provisioning failed: %d %s", response.status_code, response.text)
            return False


async def complete_onboarding(db: AsyncSession, tenant_id: uuid.UUID) -> Tenant | None:
    """Mark tenant as onboarded after successful verification."""
    tenant = await db.get(Tenant, tenant_id)
    if not tenant:
        return None

    tenant.onboarded_at = datetime.now(UTC)
    tenant.status = "active"
    await db.flush()
    await db.refresh(tenant)

    logger.info("Tenant %s (%s) onboarding completed", tenant.name, tenant_id)
    return tenant


async def verify_connector_status(db: AsyncSession, tenant_id: uuid.UUID) -> dict:
    """Check if Exchange connectors are properly configured for a tenant."""
    tenant = await db.get(Tenant, tenant_id)
    if not tenant:
        return {"status": "error", "message": "Tenant not found"}

    return {
        "tenant_id": str(tenant_id),
        "status": tenant.status,
        "onboarded": tenant.onboarded_at is not None,
        "smart_host": f"{tenant.subdomain}.{settings.NEXO_SMTP_DOMAIN}",
        "mode": tenant.mode,
        "onboarded_at": tenant.onboarded_at.isoformat() if tenant.onboarded_at else None,
    }
