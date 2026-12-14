"""Append-only application storage; no mutation or query API is exposed."""
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, Index, Numeric, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class TelemetryRecord(Base):
    __tablename__ = 'telemetry_events'
    __table_args__ = (
        CheckConstraint("level IN ('info','warn','error')", name='ck_telemetry_events_level'),
        Index('ix_telemetry_events_timestamp', 'timestamp'),
        Index('ix_telemetry_events_event_type', 'event_type'),
        Index('ix_telemetry_events_tags', 'tags', postgresql_using='gin'),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, server_default=text('gen_random_uuid()'))
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    service: Mapped[str] = mapped_column(Text, nullable=False)
    event_type: Mapped[str] = mapped_column(Text, nullable=False)
    level: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("'info'"))
    value: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    tags: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
