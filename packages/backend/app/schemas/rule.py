import uuid
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class SenderScope(str, Enum):
    all = "all"
    specific = "specific"


class RecipientScope(str, Enum):
    all = "all"
    internal = "internal"
    external = "external"


class RuleMode(str, Enum):
    cloud = "cloud"
    outlook = "outlook"
    both = "both"


class RuleCreate(BaseModel):
    signature_id: uuid.UUID
    priority: int = Field(default=0, ge=0)
    name: str = Field(..., min_length=1, max_length=255)
    is_active: bool = True

    sender_scope: SenderScope = SenderScope.all
    sender_ids: list[str] | None = None
    sender_groups: list[str] | None = None
    sender_entra_filter: dict | None = None

    recipient_scope: RecipientScope = RecipientScope.all
    recipient_ids: list[str] | None = None
    recipient_domains: list[str] | None = None

    keywords_include: list[str] | None = None
    keywords_exclude: list[str] | None = None

    scheduler_start: datetime | None = None
    scheduler_end: datetime | None = None

    mode: RuleMode = RuleMode.both


class RuleUpdate(BaseModel):
    signature_id: uuid.UUID | None = None
    priority: int | None = Field(None, ge=0)
    name: str | None = Field(None, min_length=1, max_length=255)
    is_active: bool | None = None

    sender_scope: SenderScope | None = None
    sender_ids: list[str] | None = None
    sender_groups: list[str] | None = None
    sender_entra_filter: dict | None = None

    recipient_scope: RecipientScope | None = None
    recipient_ids: list[str] | None = None
    recipient_domains: list[str] | None = None

    keywords_include: list[str] | None = None
    keywords_exclude: list[str] | None = None

    scheduler_start: datetime | None = None
    scheduler_end: datetime | None = None

    mode: RuleMode | None = None


class RuleResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    tenant_id: uuid.UUID
    signature_id: uuid.UUID
    priority: int
    name: str
    is_active: bool

    sender_scope: SenderScope
    sender_ids: list[str] | None
    sender_groups: list[str] | None
    sender_entra_filter: dict | None

    recipient_scope: RecipientScope
    recipient_ids: list[str] | None
    recipient_domains: list[str] | None

    keywords_include: list[str] | None
    keywords_exclude: list[str] | None

    scheduler_start: datetime | None
    scheduler_end: datetime | None

    mode: RuleMode
    created_at: datetime
    updated_at: datetime
