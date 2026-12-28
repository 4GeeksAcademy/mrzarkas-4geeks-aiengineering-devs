"""Durable synthetic reporting requests and server-side coverage registry."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg

revision='0023_reporting_requests'
down_revision='0022_monthly_publication'
branch_labels=None
depends_on=None


def upgrade():
    op.create_table('pipeline_requests',
        sa.Column('run_id',pg.UUID(as_uuid=True),primary_key=True),sa.Column('key_hash',sa.Text(),nullable=False,unique=True),
        sa.Column('parameter_hash',sa.Text(),nullable=False),sa.Column('environment',sa.Text(),nullable=False),
        sa.Column('country',sa.Text(),nullable=False),sa.Column('month_start',sa.Date(),nullable=False),
        sa.Column('month_end',sa.Date(),nullable=False),sa.Column('mode',sa.Text(),nullable=False),sa.Column('status',sa.Text(),nullable=False),
        sa.Column('created_at',sa.DateTime(timezone=True),nullable=False),sa.Column('started_at',sa.DateTime(timezone=True),nullable=True),
        sa.Column('finished_at',sa.DateTime(timezone=True),nullable=True),sa.Column('next_attempt_at',sa.DateTime(timezone=True),nullable=False),
        sa.Column('lease_until',sa.DateTime(timezone=True),nullable=True),sa.Column('worker_token',pg.UUID(as_uuid=True),nullable=True),
        sa.Column('attempts',sa.Integer(),nullable=False),sa.Column('records_processed',sa.Integer(),nullable=False),
        sa.Column('records_loaded',sa.Integer(),nullable=False),sa.Column('error_code',sa.Text(),nullable=True),
        sa.CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')",name='reporting_request_scope'),
        sa.CheckConstraint("status IN ('Pending','Running','Completed','Incomplete','Failed') AND attempts>=0",name='reporting_request_status'),schema='reporting')
    op.create_index('ix_reporting_requests_due','pipeline_requests',['status','next_attempt_at','created_at'],schema='reporting')
    op.create_index('uq_reporting_request_active_window','pipeline_requests',['environment','country','month_start'],
        unique=True,postgresql_where=sa.text("status IN ('Pending','Running')"),schema='reporting')
    op.create_table('source_controls',sa.Column('control_hash',sa.Text(),primary_key=True),
        sa.Column('environment',sa.Text(),nullable=False),sa.Column('country',sa.Text(),nullable=False),
        sa.Column('month_start',sa.Date(),nullable=False),sa.Column('created_at',sa.DateTime(timezone=True),nullable=False),
        sa.Column('payload',pg.JSONB(),nullable=False),
        sa.CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')",name='reporting_control_scope'),schema='reporting')


def downgrade():
    if op.get_bind().scalar(sa.text('SELECT EXISTS(SELECT 1 FROM reporting.pipeline_requests) OR EXISTS(SELECT 1 FROM reporting.source_controls)')):
        raise RuntimeError('Reporting request downgrade requires empty QA tables')
    op.drop_table('pipeline_requests',schema='reporting');op.drop_table('source_controls',schema='reporting')
