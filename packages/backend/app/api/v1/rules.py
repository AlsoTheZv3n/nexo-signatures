import uuid

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.core.deps import CurrentUser, DbSession, TenantId
from app.schemas.rule import RuleCreate, RuleResponse, RuleUpdate
from app.services import rule_service

router = APIRouter()


class RuleTestRequest(BaseModel):
    sender_email: str
    recipients: list[str]
    message_type: str = "new"


@router.get("", response_model=list[RuleResponse])
async def list_rules(db: DbSession, _user: CurrentUser, tenant_id: TenantId) -> list[RuleResponse]:
    rules = await rule_service.get_rules(db, tenant_id)
    return [RuleResponse.model_validate(r) for r in rules]


@router.post("", response_model=RuleResponse, status_code=status.HTTP_201_CREATED)
async def create_rule(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, data: RuleCreate
) -> RuleResponse:
    rule = await rule_service.create_rule(db, tenant_id, data)
    return RuleResponse.model_validate(rule)


@router.put("/{rule_id}", response_model=RuleResponse)
async def update_rule(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, rule_id: uuid.UUID, data: RuleUpdate
) -> RuleResponse:
    rule = await rule_service.update_rule(db, rule_id, tenant_id, data)
    if not rule:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rule not found")
    return RuleResponse.model_validate(rule)


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_rule(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, rule_id: uuid.UUID
) -> None:
    deleted = await rule_service.delete_rule(db, rule_id, tenant_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rule not found")


@router.post("/test")
async def test_rules(
    db: DbSession, _user: CurrentUser, tenant_id: TenantId, data: RuleTestRequest
) -> dict[str, str | None]:
    """Test which signature a user would receive based on rules."""
    # In production: use rule_engine.py to evaluate
    rules = await rule_service.get_rules(db, tenant_id)
    active_rules = [r for r in rules if r.is_active]
    if active_rules:
        matched = active_rules[0]
        return {"matched_rule": matched.name, "signature_id": str(matched.signature_id)}
    return {"matched_rule": None, "signature_id": None}
