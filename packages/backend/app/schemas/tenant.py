import uuid
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class TenantMode(str, Enum):
    cloud = "cloud"
    outlook = "outlook"
    combo = "combo"


class TenantStatus(str, Enum):
    pending = "pending"
    active = "active"
    suspended = "suspended"
    deactivated = "deactivated"


class TenantCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    m365_tenant_id: str = Field(..., min_length=1, max_length=255)
    subdomain: str = Field(..., min_length=1, max_length=63, pattern=r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?$")
    mode: TenantMode = TenantMode.combo
    license_count: int = Field(default=0, ge=0)


class TenantUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    mode: TenantMode | None = None
    license_count: int | None = Field(None, ge=0)
    status: TenantStatus | None = None


class TenantResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    name: str
    m365_tenant_id: str
    subdomain: str
    mode: TenantMode
    onboarded_at: datetime | None
    license_count: int
    status: TenantStatus
    created_at: datetime
    updated_at: datetime
