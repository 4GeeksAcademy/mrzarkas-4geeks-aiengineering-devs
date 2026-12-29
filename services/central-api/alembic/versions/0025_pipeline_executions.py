"""Synthetic Prefect execution correlation, without changing business tables."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg

revision = '0025_pipeline_executions'
down_revision = '0024_reporting_contract'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('pipeline_requests', sa.Column('heartbeat_at', sa.DateTime(timezone=True), nullable=True),
                  schema='reporting')
    op.create_table('pipeline_executions',
        sa.Column('prefect_flow_run_id', pg.UUID(as_uuid=True), primary_key=True),
        sa.Column('run_id', pg.UUID(as_uuid=True), sa.ForeignKey('reporting.pipeline_requests.run_id'), nullable=False),
        sa.Column('attempt', sa.Integer(), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('finished_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.Text(), nullable=False),
        sa.Column('error_code', sa.Text(), nullable=True),
        sa.CheckConstraint("status IN ('Running','Completed','Incomplete','Failed','Cancelled') AND attempt>=0",
                           name='pipeline_executions_status'),
        sa.CheckConstraint("finished_at IS NULL OR finished_at>=started_at", name='pipeline_executions_times'),
        sa.CheckConstraint("error_code IS NULL OR error_code IN ('SOURCE_INCOMPLETE','BACKFILL_CONTROL_MISSING',"
                           "'SOURCE_OR_WINDOW_CONFLICT','ORCHESTRATION_UNAVAILABLE','WORKER_INTERRUPTED')",
                           name='pipeline_executions_error'), schema='reporting')
    op.create_index('ix_pipeline_executions_run', 'pipeline_executions', ['run_id', 'started_at'], schema='reporting')


def downgrade():
    if op.get_bind().scalar(sa.text('SELECT EXISTS(SELECT 1 FROM reporting.pipeline_executions) '
                                   'OR EXISTS(SELECT 1 FROM reporting.pipeline_requests WHERE heartbeat_at IS NOT NULL)')):
        raise RuntimeError('Execution downgrade requires empty synthetic QA table')
    op.drop_table('pipeline_executions', schema='reporting')
    op.drop_column('pipeline_requests', 'heartbeat_at', schema='reporting')
