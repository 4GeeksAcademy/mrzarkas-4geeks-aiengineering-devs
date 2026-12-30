"""Durable extraction checkpoints, without KPI destination or publication."""
from datetime import date, datetime
from uuid import UUID

from sqlalchemy import BigInteger, Boolean, CheckConstraint, Date, DateTime, ForeignKey, ForeignKeyConstraint, Index, Integer, Numeric, Text, UniqueConstraint, text, select
from decimal import Decimal
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, column_property

from app.db.base import Base
from app.telemetry.models import SourceClosureManifest  # registers FK metadata


class PipelineRun(Base):
    __tablename__ = 'pipeline_runs'
    __table_args__ = (
        CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')", name='pipeline_runs_scope'),
        CheckConstraint("status IN ('Extracted','Incomplete')", name='pipeline_runs_extraction_status'),
        CheckConstraint('records_processed >= 0 AND window_start < window_end', name='pipeline_runs_extraction_counts'),
        Index('ix_pipeline_runs_window', 'source_instance', 'country', 'window_start', 'started_at'),
        {'schema': 'reporting'},
    )
    run_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    source_instance: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)
    country: Mapped[str] = mapped_column(Text)
    environment: Mapped[str] = mapped_column(Text)
    window_start: Mapped[date] = mapped_column(Date)
    window_end: Mapped[date] = mapped_column(Date)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(Text)
    request_hash: Mapped[str] = mapped_column(Text)
    snapshot_hash: Mapped[str] = mapped_column(Text)
    input_hash: Mapped[str] = mapped_column(Text)
    records_processed: Mapped[int] = mapped_column(Integer)
    manifest_id: Mapped[UUID] = mapped_column(ForeignKey(SourceClosureManifest.id, deferrable=True, initially='DEFERRED'))
    result: Mapped[dict] = mapped_column(JSONB)


class PipelineRunInput(Base):
    __tablename__ = 'pipeline_run_inputs'
    __table_args__ = (
        CheckConstraint("country IN ('US','UK')", name='pipeline_inputs_country'),
        CheckConstraint("event_type IN ('inbound_order_created','outbound_order_created','stock_threshold_triggered','supply_expiry_flagged')", name='pipeline_inputs_type'),
        CheckConstraint("payload->>'event_type'=event_type AND payload->>'schemaVersion'='1.4.0' "
                        "AND payload->'properties'->>'country'=country "
                        "AND payload->'properties'->>'clinic_id'=clinic_id::text", name='pipeline_inputs_payload'),
        {'schema': 'reporting'},
    )
    run_id: Mapped[UUID] = mapped_column(ForeignKey(PipelineRun.run_id), primary_key=True)
    semantic_key: Mapped[str] = mapped_column(Text, primary_key=True)
    source_row_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True))
    event_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True))
    event_type: Mapped[str] = mapped_column(Text)
    event_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    clinic_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True))
    country: Mapped[str] = mapped_column(Text)
    month_start: Mapped[date] = mapped_column(Date)
    content_hash: Mapped[str] = mapped_column(Text)
    payload: Mapped[dict] = mapped_column(JSONB)


class PipelineTransformation(Base):
    __tablename__ = 'pipeline_transformations'
    __table_args__ = (CheckConstraint('expected_rows > 0', name='pipeline_transformations_rows'), {'schema': 'reporting'})
    run_id: Mapped[UUID] = mapped_column(ForeignKey(PipelineRun.run_id), primary_key=True)
    calculation_version: Mapped[str] = mapped_column(Text, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    input_hash: Mapped[str] = mapped_column(Text)
    snapshot_hash: Mapped[str] = mapped_column(Text)
    output_hash: Mapped[str] = mapped_column(Text)
    expected_rows: Mapped[int] = mapped_column(Integer)
    result: Mapped[dict] = mapped_column(JSONB)


class PipelineRunOutput(Base):
    __tablename__ = 'pipeline_run_outputs'
    __table_args__ = (
        ForeignKeyConstraint(['run_id', 'calculation_version'], ['reporting.pipeline_transformations.run_id',
            'reporting.pipeline_transformations.calculation_version']),
        CheckConstraint("country IN ('US','UK') AND ((country='US' AND currency='USD') OR (country='UK' AND currency='GBP'))", name='pipeline_outputs_currency'),
        CheckConstraint('supply_consumption_count>=0 AND critical_stockout_count>=0 AND expiry_risk_count>=0', name='pipeline_outputs_counts'),
        CheckConstraint('EXTRACT(DAY FROM month_start)=1', name='pipeline_outputs_month'),
        {'schema': 'reporting'},
    )
    run_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    calculation_version: Mapped[str] = mapped_column(Text, primary_key=True)
    clinic_id: Mapped[str] = mapped_column(Text, primary_key=True)
    month_start: Mapped[date] = mapped_column(Date, primary_key=True)
    country: Mapped[str] = mapped_column(Text)
    total_supply_cost: Mapped[Decimal] = mapped_column(Numeric)
    supply_consumption_count: Mapped[int] = mapped_column(Integer)
    critical_stockout_count: Mapped[int] = mapped_column(Integer)
    expiry_risk_count: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(Text)


class PipelineWindowLock(Base):
    __tablename__ = 'pipeline_window_locks'
    __table_args__ = (CheckConstraint("country IN ('US','UK') AND environment IN ('development','test') AND fencing_token>0", name='pipeline_window_scope'), {'schema': 'reporting'})
    source_instance: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    country: Mapped[str] = mapped_column(Text, primary_key=True)
    month_start: Mapped[date] = mapped_column(Date, primary_key=True)
    environment: Mapped[str] = mapped_column(Text)
    owner_run_id: Mapped[UUID | None] = mapped_column(ForeignKey(PipelineRun.run_id), nullable=True)
    fencing_token: Mapped[int] = mapped_column(BigInteger)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class PipelinePublication(Base):
    __tablename__ = 'pipeline_publications'
    __table_args__ = (CheckConstraint("country IN ('US','UK') AND environment IN ('development','test') AND generation>0 AND rows_loaded>0", name='pipeline_publication_scope'), {'schema': 'reporting'})
    run_id: Mapped[UUID] = mapped_column(ForeignKey(PipelineRun.run_id), primary_key=True)
    parent_run_id: Mapped[UUID | None] = mapped_column(ForeignKey('reporting.pipeline_publications.run_id'), nullable=True)
    source_instance: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True))
    environment: Mapped[str] = mapped_column(Text)
    country: Mapped[str] = mapped_column(Text)
    month_start: Mapped[date] = mapped_column(Date)
    generation: Mapped[int] = mapped_column(BigInteger)
    rows_loaded: Mapped[int] = mapped_column(Integer)
    snapshot_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    output_hash: Mapped[str] = mapped_column(Text)
    result: Mapped[dict] = mapped_column(JSONB)


class MonthlyPublicationState(Base):
    __tablename__ = 'monthly_publication_state'
    __table_args__ = (CheckConstraint("country IN ('US','UK') AND environment IN ('development','test') AND generation>=0", name='monthly_publication_scope'), {'schema': 'reporting'})
    country: Mapped[str] = mapped_column(Text, primary_key=True)
    month_start: Mapped[date] = mapped_column(Date, primary_key=True)
    source_instance: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True))
    environment: Mapped[str] = mapped_column(Text)
    generation: Mapped[int] = mapped_column(BigInteger)
    current_run_id: Mapped[UUID | None] = mapped_column(ForeignKey(PipelinePublication.run_id, deferrable=True, initially='DEFERRED'), nullable=True)
    snapshot_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    output_hash: Mapped[str | None] = mapped_column(Text, nullable=True)
    clinic_ids: Mapped[list] = mapped_column(JSONB)


class MonthlyClinicSupplyLineage(Base):
    __tablename__ = 'monthly_clinic_supply_lineage'
    __table_args__ = (CheckConstraint('publication_generation>0', name='monthly_lineage_generation'), {'schema': 'reporting'})
    monthly_id: Mapped[UUID] = mapped_column(ForeignKey('reporting.monthly_clinic_supply_performance.id'), primary_key=True)
    run_id: Mapped[UUID] = mapped_column(ForeignKey(PipelineRun.run_id))
    calculation_version: Mapped[str] = mapped_column(Text)
    source_manifest_hash: Mapped[str] = mapped_column(Text)
    publication_generation: Mapped[int] = mapped_column(BigInteger)


class MonthlyClinicSupplyPerformance(Base):
    __tablename__ = 'monthly_clinic_supply_performance'
    __table_args__ = (
        UniqueConstraint('clinic_id', 'month_start', name='uq_monthly_clinic_supply_contract'),
        CheckConstraint("country IN ('US','UK') AND ((country='US' AND currency='USD') OR (country='UK' AND currency='GBP'))", name='monthly_contract_currency'),
        CheckConstraint('supply_consumption_count>=0 AND critical_stockout_count>=0 AND expiry_risk_count>=0', name='monthly_contract_counts'),
        CheckConstraint('EXTRACT(DAY FROM month_start)=1', name='monthly_contract_month'),
        Index('ix_mcsp_contract_month_country', 'month_start', 'country'), {'schema': 'reporting'})
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, server_default=text('gen_random_uuid()'))
    clinic_id: Mapped[str] = mapped_column(Text)
    country: Mapped[str] = mapped_column(Text)
    month_start: Mapped[date] = mapped_column(Date)
    total_supply_cost: Mapped[Decimal] = mapped_column(Numeric, server_default=text('0'))
    supply_consumption_count: Mapped[int] = mapped_column(Integer, server_default=text('0'))
    critical_stockout_count: Mapped[int] = mapped_column(Integer, server_default=text('0'))
    expiry_risk_count: Mapped[int] = mapped_column(Integer, server_default=text('0'))
    currency: Mapped[str] = mapped_column(Text)
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text('now()'))
    # Read-only projections preserve existing internal readers without adding
    # columns to the public monthly table. The publisher writes lineage explicitly.
    run_id = column_property(select(MonthlyClinicSupplyLineage.run_id)
        .where(MonthlyClinicSupplyLineage.monthly_id == id).correlate_except(MonthlyClinicSupplyLineage).scalar_subquery())
    calculation_version = column_property(select(MonthlyClinicSupplyLineage.calculation_version)
        .where(MonthlyClinicSupplyLineage.monthly_id == id).correlate_except(MonthlyClinicSupplyLineage).scalar_subquery())
    source_manifest_hash = column_property(select(MonthlyClinicSupplyLineage.source_manifest_hash)
        .where(MonthlyClinicSupplyLineage.monthly_id == id).correlate_except(MonthlyClinicSupplyLineage).scalar_subquery())
    publication_generation = column_property(select(MonthlyClinicSupplyLineage.publication_generation)
        .where(MonthlyClinicSupplyLineage.monthly_id == id).correlate_except(MonthlyClinicSupplyLineage).scalar_subquery())


class ReportingRequest(Base):
    __tablename__ = 'pipeline_requests'
    __table_args__ = (
        CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')",name='reporting_request_scope'),
        CheckConstraint("status IN ('Pending','Running','Completed','Incomplete','Failed') AND attempts>=0",name='reporting_request_status'),
        Index('ix_reporting_requests_due','status','next_attempt_at','created_at'),
        Index('uq_reporting_request_active_window','environment','country','month_start',unique=True,
              postgresql_where=text("status IN ('Pending','Running')")),{'schema':'reporting'})
    run_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True),primary_key=True)
    key_hash: Mapped[str] = mapped_column(Text,unique=True)
    parameter_hash: Mapped[str] = mapped_column(Text)
    environment: Mapped[str] = mapped_column(Text)
    country: Mapped[str] = mapped_column(Text)
    month_start: Mapped[date] = mapped_column(Date)
    month_end: Mapped[date] = mapped_column(Date)
    mode: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)
    next_attempt_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    lease_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True),nullable=True)
    worker_token: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True),nullable=True)
    heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    attempts: Mapped[int] = mapped_column(Integer)
    records_processed: Mapped[int] = mapped_column(Integer)
    records_loaded: Mapped[int] = mapped_column(Integer)
    error_code: Mapped[str | None] = mapped_column(Text,nullable=True)


class ReportingControl(Base):
    __tablename__ = 'source_controls'
    __table_args__ = (CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')",name='reporting_control_scope'),{'schema':'reporting'})
    control_hash: Mapped[str] = mapped_column(Text,primary_key=True)
    environment: Mapped[str] = mapped_column(Text)
    country: Mapped[str] = mapped_column(Text)
    month_start: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    payload: Mapped[dict] = mapped_column(JSONB)


class PipelineExecution(Base):
    __tablename__ = 'pipeline_executions'
    __table_args__ = (
        CheckConstraint("status IN ('Running','Completed','Incomplete','Failed','Cancelled') AND attempt>=0",
                        name='pipeline_executions_status'),
        CheckConstraint('finished_at IS NULL OR finished_at>=started_at', name='pipeline_executions_times'),
        CheckConstraint("error_code IS NULL OR error_code IN ('SOURCE_INCOMPLETE','BACKFILL_CONTROL_MISSING',"
                        "'SOURCE_OR_WINDOW_CONFLICT','ORCHESTRATION_UNAVAILABLE','WORKER_INTERRUPTED')",
                        name='pipeline_executions_error'),
        Index('ix_pipeline_executions_run', 'run_id', 'started_at'), {'schema': 'reporting'})
    prefect_flow_run_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    run_id: Mapped[UUID] = mapped_column(ForeignKey(ReportingRequest.run_id))
    attempt: Mapped[int] = mapped_column(Integer)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(Text)
    error_code: Mapped[str | None] = mapped_column(Text, nullable=True)


class PipelineExecutionDiagnostic(Base):
    """Secondary outcomes; never changes the public run-status or business schema."""
    __tablename__ = 'pipeline_execution_diagnostics'
    __table_args__ = (
        CheckConstraint("task_name IN ('calculate-business-metrics','evaluate-business-publication')", name='pipeline_diagnostic_task'),
        CheckConstraint("status IN ('Completed','Failed') AND origin IN ('CLI','API','scheduled')", name='pipeline_diagnostic_state'),
        CheckConstraint("error_code IS NULL OR error_code IN ('EVALUATION_FAILED','CACHE_RECOMPUTED','TRANSFORMATION_FAILED')", name='pipeline_diagnostic_error'),
        {'schema': 'reporting'},
    )
    prefect_flow_run_id: Mapped[UUID] = mapped_column(ForeignKey(PipelineExecution.prefect_flow_run_id), primary_key=True)
    task_name: Mapped[str] = mapped_column(Text, primary_key=True)
    status: Mapped[str] = mapped_column(Text)
    error_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    cache_hit: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    origin: Mapped[str] = mapped_column(Text)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
