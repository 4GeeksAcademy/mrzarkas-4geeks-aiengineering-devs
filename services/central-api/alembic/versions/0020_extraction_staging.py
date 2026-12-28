"""Internal synthetic extraction checkpoints and canonical input staging."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg

revision = '0020_extraction_staging'
down_revision = '0019_source_closure'
branch_labels = None
depends_on = None


def upgrade():
    op.execute('CREATE SCHEMA IF NOT EXISTS reporting')
    op.create_table('pipeline_runs',
        sa.Column('run_id', pg.UUID(as_uuid=True), primary_key=True),
        sa.Column('source_instance', pg.UUID(as_uuid=True), nullable=True),
        sa.Column('country', sa.Text(), nullable=False),
        sa.Column('environment', sa.Text(), nullable=False),
        sa.Column('window_start', sa.Date(), nullable=False),
        sa.Column('window_end', sa.Date(), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', sa.Text(), nullable=False),
        sa.Column('request_hash', sa.Text(), nullable=False),
        sa.Column('snapshot_hash', sa.Text(), nullable=False),
        sa.Column('input_hash', sa.Text(), nullable=False),
        sa.Column('records_processed', sa.Integer(), nullable=False),
        sa.Column('manifest_id', pg.UUID(as_uuid=True), sa.ForeignKey('telemetry_source_closure.id', deferrable=True, initially='DEFERRED'), nullable=False),
        sa.Column('result', pg.JSONB(), nullable=False),
        sa.CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')", name='pipeline_runs_scope'),
        sa.CheckConstraint("status IN ('Extracted','Incomplete')", name='pipeline_runs_extraction_status'),
        sa.CheckConstraint('records_processed>=0 AND window_start<window_end', name='pipeline_runs_extraction_counts'),
        schema='reporting')
    op.create_index('ix_pipeline_runs_window', 'pipeline_runs',
                    ['source_instance', 'country', 'window_start', 'started_at'], schema='reporting')
    op.create_table('pipeline_run_inputs',
        sa.Column('run_id', pg.UUID(as_uuid=True), sa.ForeignKey('reporting.pipeline_runs.run_id'), primary_key=True),
        sa.Column('semantic_key', sa.Text(), primary_key=True),
        sa.Column('source_row_id', pg.UUID(as_uuid=True), nullable=False),
        sa.Column('event_id', pg.UUID(as_uuid=True), nullable=False),
        sa.Column('event_type', sa.Text(), nullable=False),
        sa.Column('event_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('clinic_id', pg.UUID(as_uuid=True), nullable=False),
        sa.Column('country', sa.Text(), nullable=False),
        sa.Column('month_start', sa.Date(), nullable=False),
        sa.Column('content_hash', sa.Text(), nullable=False),
        sa.Column('payload', pg.JSONB(), nullable=False),
        sa.CheckConstraint("country IN ('US','UK')", name='pipeline_inputs_country'),
        sa.CheckConstraint("event_type IN ('inbound_order_created','outbound_order_created','stock_threshold_triggered','supply_expiry_flagged')", name='pipeline_inputs_type'),
        sa.CheckConstraint("payload->>'event_type'=event_type AND payload->>'schemaVersion'='1.4.0' "
                           "AND payload->'properties'->>'country'=country "
                           "AND payload->'properties'->>'clinic_id'=clinic_id::text", name='pipeline_inputs_payload'),
        schema='reporting')


def downgrade():
    if op.get_bind().scalar(sa.text('SELECT EXISTS(SELECT 1 FROM reporting.pipeline_runs)')):
        raise RuntimeError('Extraction downgrade requires an empty QA run table')
    op.drop_table('pipeline_run_inputs', schema='reporting')
    op.drop_table('pipeline_runs', schema='reporting')
    # Preserve the schema: it might contain unrelated reporting objects.
