import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.core.security import decode_access_token


class TenantContextMiddleware(BaseHTTPMiddleware):
    """
    Extracts tenant_id from JWT or X-Tenant-Id header and attaches it to request.state.
    Internal endpoints (prefixed /internal/) bypass JWT and use X-Tenant-Id header directly.
    """

    SKIP_PATHS = {"/health", "/docs", "/redoc", "/openapi.json"}

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request.state.tenant_id = None

        if request.url.path in self.SKIP_PATHS:
            return await call_next(request)

        # Internal endpoints: trust X-Tenant-Id header (service-to-service)
        if request.url.path.startswith("/internal/"):
            tenant_header = request.headers.get("X-Tenant-Id")
            if tenant_header:
                request.state.tenant_id = uuid.UUID(tenant_header)
            return await call_next(request)

        # Public endpoints: extract tenant_id from JWT
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1]
            try:
                token_data = decode_access_token(token)
                request.state.tenant_id = uuid.UUID(token_data.tenant_id)
            except (ValueError, AttributeError):
                pass

        return await call_next(request)
