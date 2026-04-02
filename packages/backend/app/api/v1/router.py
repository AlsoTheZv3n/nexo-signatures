from fastapi import APIRouter

from app.api.v1 import addin, attributes, audit, auth, licenses, me, rules, signatures, tenants

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(tenants.router, prefix="/tenants", tags=["tenants"])
api_router.include_router(signatures.router, prefix="/signatures", tags=["signatures"])
api_router.include_router(rules.router, prefix="/rules", tags=["rules"])
api_router.include_router(licenses.router, prefix="/licenses", tags=["licenses"])
api_router.include_router(addin.router, prefix="/addin", tags=["addin"])
api_router.include_router(attributes.router, prefix="/attributes", tags=["attributes"])
api_router.include_router(me.router, prefix="/me", tags=["me"])
api_router.include_router(audit.router, prefix="/audit", tags=["audit"])
