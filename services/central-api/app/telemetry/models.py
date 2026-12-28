"""Append-only application storage; no mutation or query API is exposed."""
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Index, Numeric, Text, text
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


class TelemetryIngestion(Base):
    """Durable identity and receipt metadata; historical receipt may be unknown."""
    __tablename__ = 'telemetry_ingestion'

    event_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    record_id: Mapped[UUID] = mapped_column(
        ForeignKey('telemetry_events.id', deferrable=True, initially='DEFERRED'), unique=True)
    content_hash: Mapped[str] = mapped_column(Text, nullable=False)
    received_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SupplyOutbox(Base):
    """Only authorized immutable supply facts; delivery state never changes payload."""
    __tablename__ = 'telemetry_supply_outbox'
    __table_args__ = (
        CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')", name='supply_outbox_scope'),
        CheckConstraint("event_type IN ('inbound_order_created','outbound_order_created','stock_threshold_triggered','direct_stock_edit_rejected','supply_expiry_flagged')", name='supply_outbox_type'),
        CheckConstraint("payload->>'eventId'=event_id::text AND payload->>'event_type'=event_type "
            "AND payload->>'schemaVersion'='1.4.0' AND payload->'properties'->>'country'=country "
            "AND payload->'properties'->>'jurisdiction'=country AND payload->'properties'->>'environment'=environment",
            name='supply_outbox_payload'),
        CheckConstraint('attempts>=0', name='supply_outbox_attempts'),
        Index('ix_supply_outbox_pending', 'environment', 'country', 'next_attempt_at', 'created_at', 'event_id',
              postgresql_where=text('delivered_at IS NULL')),
    )
    event_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    environment: Mapped[str] = mapped_column(Text)
    country: Mapped[str] = mapped_column(Text)
    event_type: Mapped[str] = mapped_column(Text)
    payload: Mapped[dict] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    next_attempt_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    attempts: Mapped[int] = mapped_column(default=0)
    error_code: Mapped[str | None] = mapped_column(Text, nullable=True)


class SupplyExpiryScan(Base):
    """Progress committed with observed flags; not a monthly completeness certificate."""
    __tablename__ = 'telemetry_supply_expiry_scan'
    __table_args__ = (CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')",
                                     name='supply_expiry_scan_scope'),)
    environment: Mapped[str] = mapped_column(Text, primary_key=True)
    country: Mapped[str] = mapped_column(Text, primary_key=True)
    cursor: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    scan_day: Mapped[date] = mapped_column(Date)
    next_scan_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_complete_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SourceClosureManifest(Base):
    """Immutable synthetic snapshot result; not a business publication."""
    __tablename__ = 'telemetry_source_closure'
    __table_args__ = (
        CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')", name='source_closure_scope'),
        CheckConstraint("status IN ('Complete','Incomplete')", name='source_closure_status'),
        CheckConstraint('period_start < period_end', name='source_closure_period'),
        Index('ix_source_closure_period', 'environment', 'country', 'period_start', 'snapshot_at'),
    )
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    environment: Mapped[str] = mapped_column(Text)
    country: Mapped[str] = mapped_column(Text)
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    snapshot_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    input_hash: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text)
    result: Mapped[dict] = mapped_column(JSONB)
