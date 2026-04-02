import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class LicenseUpdate(BaseModel):
    user_limit: int | None = Field(None, ge=0)
    plan: str | None = Field(None, min_length=1, max_length=50)
    valid_until: datetime | None = None


class LicenseResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    tenant_id: uuid.UUID
    user_limit: int
    used_count: int
    valid_until: datetime | None
    plan: str
    created_at: datetime
    updated_at: datetime


class LicenseUsageResponse(BaseModel):
    tenant_id: uuid.UUID
    plan: str
    user_limit: int
    used_count: int
    valid_until: datetime | None
    usage_percent: float
