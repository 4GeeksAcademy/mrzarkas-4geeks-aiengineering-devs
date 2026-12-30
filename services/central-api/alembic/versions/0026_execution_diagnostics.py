"""Authorized synthetic secondary diagnostics; prior contracts remain untouched."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg

revision = '0026_execution_diagnostics'
down_revision = '0025_pipeline_executions'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('pipeline_execution_diagnostics',
        sa.Column('prefect_flow_run_id', pg.UUID(as_uuid=True),
                  sa.ForeignKey('reporting.pipeline_executions.prefect_flow_run_id'), primary_key=True),
        sa.Column('task_name', sa.Text(), primary_key=True),
        sa.Column('status', sa.Text(), nullable=False), sa.Column('error_code', sa.Text(), nullable=True),
        sa.Column('cache_hit', sa.Boolean(), nullable=True), sa.Column('origin', sa.Text(), nullable=False),
        sa.Column('observed_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("task_name IN ('calculate-business-metrics','evaluate-business-publication')", name='pipeline_diagnostic_task'),
        sa.CheckConstraint("status IN ('Completed','Failed') AND origin IN ('CLI','API','scheduled')", name='pipeline_diagnostic_state'),
        sa.CheckConstraint("error_code IS NULL OR error_code IN ('EVALUATION_FAILED','CACHE_RECOMPUTED','TRANSFORMATION_FAILED')", name='pipeline_diagnostic_error'),
        schema='reporting')


def downgrade():
    if op.get_bind().scalar(sa.text('SELECT EXISTS(SELECT 1 FROM reporting.pipeline_execution_diagnostics)')):
        raise RuntimeError('Diagnostic downgrade requires empty synthetic QA table')
    op.drop_table('pipeline_execution_diagnostics', schema='reporting')
