import uuid
from datetime import datetime

from fastapi import APIRouter, Query
from pydantic import BaseModel
from sqlalchemy import select

from app.core.deps import CurrentUser, DbSession, TenantId
from app.models.audit_log import AuditLog

router = APIRouter()


class AuditLogResponse(BaseModel):
    model_config = {"from_attributes": True}
    id: uuid.UUID
    actor_email: str
    action: str
    resource_type: str
    resource_id: str | None
    details: dict | None
    created_at: datetime


@router.get("", response_model=list[AuditLogResponse])
async def list_audit_logs(
    db: DbSession,
    _user: CurrentUser,
    tenant_id: TenantId,
    action: str | None = Query(None),
    resource_type: str | None = Query(None),
    limit: int = Query(default=50, le=200),
) -> list[AuditLogResponse]:
    query = select(AuditLog).where(AuditLog.tenant_id == tenant_id)

    if action:
        query = query.where(AuditLog.action == action)
    if resource_type:
        query = query.where(AuditLog.resource_type == resource_type)

    query = query.order_by(AuditLog.created_at.desc()).limit(limit)
    result = await db.execute(query)

    return [AuditLogResponse.model_validate(log) for log in result.scalars().all()]
