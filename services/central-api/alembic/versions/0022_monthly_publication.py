"""Atomic monthly synthetic publication and durable fencing leases."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg

revision = '0022_monthly_publication'
down_revision = '0021_metric_outputs'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('pipeline_window_locks',
        sa.Column('source_instance', pg.UUID(as_uuid=True), primary_key=True),
        sa.Column('country', sa.Text(), primary_key=True),
        sa.Column('month_start', sa.Date(), primary_key=True),
        sa.Column('environment', sa.Text(), nullable=False),
        sa.Column('owner_run_id', pg.UUID(as_uuid=True), sa.ForeignKey('reporting.pipeline_runs.run_id'), nullable=True),
        sa.Column('fencing_token', sa.BigInteger(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("country IN ('US','UK') AND environment IN ('development','test') AND fencing_token>0", name='pipeline_window_scope'), schema='reporting')
    op.create_table('pipeline_publications',
        sa.Column('run_id', pg.UUID(as_uuid=True), sa.ForeignKey('reporting.pipeline_runs.run_id'), primary_key=True),
        sa.Column('parent_run_id', pg.UUID(as_uuid=True), sa.ForeignKey('reporting.pipeline_publications.run_id'), nullable=True),
        sa.Column('source_instance', pg.UUID(as_uuid=True), nullable=False),
        sa.Column('environment', sa.Text(), nullable=False), sa.Column('country', sa.Text(), nullable=False),
        sa.Column('month_start', sa.Date(), nullable=False), sa.Column('generation', sa.BigInteger(), nullable=False),
        sa.Column('rows_loaded', sa.Integer(), nullable=False),
        sa.Column('snapshot_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('computed_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('output_hash', sa.Text(), nullable=False), sa.Column('result', pg.JSONB(), nullable=False),
        sa.CheckConstraint("country IN ('US','UK') AND environment IN ('development','test') AND generation>0 AND rows_loaded>0", name='pipeline_publication_scope'), schema='reporting')
    op.create_table('monthly_publication_state',
        sa.Column('country', sa.Text(), primary_key=True), sa.Column('month_start', sa.Date(), primary_key=True),
        sa.Column('source_instance', pg.UUID(as_uuid=True), nullable=False), sa.Column('environment', sa.Text(), nullable=False),
        sa.Column('generation', sa.BigInteger(), nullable=False),
        sa.Column('current_run_id', pg.UUID(as_uuid=True), sa.ForeignKey('reporting.pipeline_publications.run_id', deferrable=True, initially='DEFERRED'), nullable=True),
        sa.Column('snapshot_at', sa.DateTime(timezone=True), nullable=True), sa.Column('output_hash', sa.Text(), nullable=True),
        sa.Column('clinic_ids', pg.JSONB(), nullable=False),
        sa.CheckConstraint("country IN ('US','UK') AND environment IN ('development','test') AND generation>=0", name='monthly_publication_scope'), schema='reporting')
    op.create_table('monthly_clinic_supply_performance',
        sa.Column('id', pg.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('clinic_id', sa.Text(), nullable=False), sa.Column('country', sa.Text(), nullable=False),
        sa.Column('month_start', sa.Date(), nullable=False), sa.Column('total_supply_cost', sa.Numeric(), nullable=False, server_default='0'),
        sa.Column('supply_consumption_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('critical_stockout_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('expiry_risk_count', sa.Integer(), nullable=False, server_default='0'), sa.Column('currency', sa.Text(), nullable=False),
        sa.Column('computed_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('run_id', pg.UUID(as_uuid=True), sa.ForeignKey('reporting.pipeline_runs.run_id'), nullable=False),
        sa.Column('calculation_version', sa.Text(), nullable=False), sa.Column('source_manifest_hash', sa.Text(), nullable=False),
        sa.Column('publication_generation', sa.BigInteger(), nullable=False),
        sa.UniqueConstraint('clinic_id','month_start', name='uq_monthly_clinic_supply'),
        sa.CheckConstraint("country IN ('US','UK') AND ((country='US' AND currency='USD') OR (country='UK' AND currency='GBP'))", name='monthly_clinic_currency'),
        sa.CheckConstraint('supply_consumption_count>=0 AND critical_stockout_count>=0 AND expiry_risk_count>=0', name='monthly_clinic_counts'),
        sa.CheckConstraint('EXTRACT(DAY FROM month_start)=1 AND publication_generation>0', name='monthly_clinic_month'), schema='reporting')
    op.create_index('ix_mcsp_month_country','monthly_clinic_supply_performance',['month_start','country'],schema='reporting')


def downgrade():
    if op.get_bind().scalar(sa.text('SELECT EXISTS(SELECT 1 FROM reporting.pipeline_publications) '
        'OR EXISTS(SELECT 1 FROM reporting.pipeline_window_locks) '
        'OR EXISTS(SELECT 1 FROM reporting.monthly_publication_state) '
        'OR EXISTS(SELECT 1 FROM reporting.monthly_clinic_supply_performance)')):
        raise RuntimeError('Monthly publication downgrade requires empty QA tables')
    op.drop_table('monthly_clinic_supply_performance',schema='reporting')
    op.drop_table('monthly_publication_state',schema='reporting')
    op.drop_table('pipeline_publications',schema='reporting')
    op.drop_table('pipeline_window_locks',schema='reporting')
