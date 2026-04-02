import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class SignatureCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    html_template: str = Field(default="")
    thumbnail_url: str | None = Field(None, max_length=500)


class SignatureUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    html_template: str | None = None
    thumbnail_url: str | None = Field(None, max_length=500)


class SignatureResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    tenant_id: uuid.UUID
    name: str
    html_template: str
    thumbnail_url: str | None
    created_at: datetime
    updated_at: datetime
    created_by: str | None
