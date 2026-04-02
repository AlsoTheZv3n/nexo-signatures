import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.types import GUID


class Tenant(Base):
    __tablename__ = "tenants"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    m365_tenant_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    subdomain: Mapped[str] = mapped_column(String(63), unique=True, nullable=False)
    mode: Mapped[str] = mapped_column(String(20), nullable=False, default="combo")
    onboarded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    license_count: Mapped[int] = mapped_column(nullable=False, default=0)
    oauth_token: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    signatures: Mapped[list["Signature"]] = relationship(back_populates="tenant", cascade="all, delete-orphan")  # noqa: F821
    rules: Mapped[list["Rule"]] = relationship(back_populates="tenant", cascade="all, delete-orphan")  # noqa: F821
    user_attributes: Mapped[list["UserAttribute"]] = relationship(back_populates="tenant", cascade="all, delete-orphan")  # noqa: F821
    custom_attribute_definitions: Mapped[list["CustomAttributeDefinition"]] = relationship(back_populates="tenant", cascade="all, delete-orphan")  # noqa: F821
    licenses: Mapped[list["License"]] = relationship(back_populates="tenant", cascade="all, delete-orphan")  # noqa: F821
