from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.core.security import TokenPayload, create_access_token

router = APIRouter()


class TokenRequest(BaseModel):
    m365_tenant_id: str
    user_id: str
    email: str
    role: str = "admin"


class TenantConsentRequest(BaseModel):
    m365_tenant_id: str
    authorization_code: str
    redirect_uri: str


@router.post("/token", response_model=TokenPayload)
async def authenticate(request: TokenRequest) -> TokenPayload:
    """
    Validate MSAL token and issue a NEXO JWT.
    In production this validates the Azure AD token via MSAL.
    For development, it issues a token directly.
    """
    if not request.m365_tenant_id or not request.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="m365_tenant_id and user_id are required",
        )

    access_token = create_access_token(
        subject=request.user_id,
        tenant_id=request.m365_tenant_id,
        role=request.role,
    )
    return TokenPayload(access_token=access_token)


@router.post("/tenant")
async def tenant_consent(request: TenantConsentRequest) -> dict[str, str]:
    """
    Handle OAuth2 admin consent flow for a tenant.
    Exchanges authorization code for tokens and stores them.
    """
    if not request.authorization_code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="authorization_code is required",
        )

    # In production: exchange auth code via MSAL ConfidentialClientApplication
    # Store refresh token encrypted in tenant record
    return {"status": "consent_granted", "m365_tenant_id": request.m365_tenant_id}
