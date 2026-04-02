import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.rule import Rule
from app.schemas.rule import RuleCreate, RuleUpdate


async def get_rules(db: AsyncSession, tenant_id: uuid.UUID) -> list[Rule]:
    result = await db.execute(
        select(Rule).where(Rule.tenant_id == tenant_id).order_by(Rule.priority.asc())
    )
    return list(result.scalars().all())


async def get_rule(db: AsyncSession, rule_id: uuid.UUID, tenant_id: uuid.UUID) -> Rule | None:
    result = await db.execute(
        select(Rule).where(Rule.id == rule_id, Rule.tenant_id == tenant_id)
    )
    return result.scalar_one_or_none()


async def create_rule(db: AsyncSession, tenant_id: uuid.UUID, data: RuleCreate) -> Rule:
    rule = Rule(**data.model_dump(), tenant_id=tenant_id)
    db.add(rule)
    await db.flush()
    await db.refresh(rule)
    return rule


async def update_rule(
    db: AsyncSession, rule_id: uuid.UUID, tenant_id: uuid.UUID, data: RuleUpdate
) -> Rule | None:
    rule = await get_rule(db, rule_id, tenant_id)
    if not rule:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(rule, field, value)
    await db.flush()
    await db.refresh(rule)
    return rule


async def delete_rule(db: AsyncSession, rule_id: uuid.UUID, tenant_id: uuid.UUID) -> bool:
    rule = await get_rule(db, rule_id, tenant_id)
    if not rule:
        return False
    await db.delete(rule)
    await db.flush()
    return True
