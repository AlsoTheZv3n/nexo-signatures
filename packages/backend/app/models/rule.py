import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.types import GUID, ArrayType, JSONType


class Rule(Base):
    __tablename__ = "rules"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True
    )
    signature_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("signatures.id", ondelete="CASCADE"), nullable=False, index=True
    )
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    sender_scope: Mapped[str] = mapped_column(String(20), nullable=False, default="all")
    sender_ids: Mapped[list[str] | None] = mapped_column(ArrayType(), nullable=True)
    sender_groups: Mapped[list[str] | None] = mapped_column(ArrayType(), nullable=True)
    sender_entra_filter: Mapped[dict | None] = mapped_column(JSONType(), nullable=True)

    recipient_scope: Mapped[str] = mapped_column(String(20), nullable=False, default="all")
    recipient_ids: Mapped[list[str] | None] = mapped_column(ArrayType(), nullable=True)
    recipient_domains: Mapped[list[str] | None] = mapped_column(ArrayType(), nullable=True)

    keywords_include: Mapped[list[str] | None] = mapped_column(ArrayType(), nullable=True)
    keywords_exclude: Mapped[list[str] | None] = mapped_column(ArrayType(), nullable=True)

    scheduler_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    scheduler_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    mode: Mapped[str] = mapped_column(String(20), nullable=False, default="both")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    tenant: Mapped["Tenant"] = relationship(back_populates="rules")  # noqa: F821
    signature: Mapped["Signature"] = relationship(back_populates="rules")  # noqa: F821
