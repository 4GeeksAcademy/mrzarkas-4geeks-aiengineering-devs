"""Separate monthly contract columns and lineage, retaining the original table."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg

revision = '0024_reporting_contract'
down_revision = '0023_reporting_requests'
branch_labels = None
depends_on = None


def upgrade():
    op.execute('LOCK TABLE reporting.pipeline_window_locks, reporting.monthly_publication_state, '
               'reporting.monthly_clinic_supply_performance IN ACCESS EXCLUSIVE MODE')
    if op.get_bind().scalar(sa.text('SELECT EXISTS(SELECT 1 FROM reporting.pipeline_window_locks '
        'WHERE owner_run_id IS NOT NULL AND expires_at > clock_timestamp())')):
        raise RuntimeError('Reporting contract migration requires no active publisher')
    op.rename_table('monthly_clinic_supply_performance', 'monthly_clinic_supply_performance_legacy', schema='reporting')
    op.create_table('monthly_clinic_supply_performance',
        sa.Column('id', pg.UUID(as_uuid=True), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('clinic_id', sa.Text(), nullable=False), sa.Column('country', sa.Text(), nullable=False),
        sa.Column('month_start', sa.Date(), nullable=False),
        sa.Column('total_supply_cost', sa.Numeric(), nullable=False, server_default='0'),
        sa.Column('supply_consumption_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('critical_stockout_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('expiry_risk_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('currency', sa.Text(), nullable=False),
        sa.Column('computed_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id', name='pk_monthly_supply_contract'),
        sa.UniqueConstraint('clinic_id', 'month_start', name='uq_monthly_clinic_supply_contract'),
        sa.CheckConstraint("country IN ('US','UK') AND ((country='US' AND currency='USD') OR (country='UK' AND currency='GBP'))", name='monthly_contract_currency'),
        sa.CheckConstraint('supply_consumption_count>=0 AND critical_stockout_count>=0 AND expiry_risk_count>=0', name='monthly_contract_counts'),
        sa.CheckConstraint('EXTRACT(DAY FROM month_start)=1', name='monthly_contract_month'), schema='reporting')
    op.create_index('ix_mcsp_contract_month_country', 'monthly_clinic_supply_performance', ['month_start', 'country'], schema='reporting')
    op.create_table('monthly_clinic_supply_lineage',
        sa.Column('monthly_id', pg.UUID(as_uuid=True), sa.ForeignKey('reporting.monthly_clinic_supply_performance.id'), primary_key=True),
        sa.Column('run_id', pg.UUID(as_uuid=True), sa.ForeignKey('reporting.pipeline_runs.run_id'), nullable=False),
        sa.Column('calculation_version', sa.Text(), nullable=False),
        sa.Column('source_manifest_hash', sa.Text(), nullable=False),
        sa.Column('publication_generation', sa.BigInteger(), nullable=False),
        sa.CheckConstraint('publication_generation>0', name='monthly_lineage_generation'), schema='reporting')
    op.execute('INSERT INTO reporting.monthly_clinic_supply_performance '
        '(id,clinic_id,country,month_start,total_supply_cost,supply_consumption_count,critical_stockout_count,expiry_risk_count,currency,computed_at) '
        'SELECT id,clinic_id,country,month_start,total_supply_cost,supply_consumption_count,critical_stockout_count,expiry_risk_count,currency,computed_at '
        'FROM reporting.monthly_clinic_supply_performance_legacy')
    op.execute('INSERT INTO reporting.monthly_clinic_supply_lineage '
        '(monthly_id,run_id,calculation_version,source_manifest_hash,publication_generation) '
        'SELECT id,run_id,calculation_version,source_manifest_hash,publication_generation '
        'FROM reporting.monthly_clinic_supply_performance_legacy')


def downgrade():
    if op.get_bind().scalar(sa.text('SELECT EXISTS(SELECT 1 FROM reporting.monthly_clinic_supply_performance) '
        'OR EXISTS(SELECT 1 FROM reporting.monthly_clinic_supply_lineage) '
        'OR EXISTS(SELECT 1 FROM reporting.monthly_clinic_supply_performance_legacy)')):
        raise RuntimeError('Reporting contract downgrade requires empty QA tables; populated data are retained')
    op.drop_table('monthly_clinic_supply_lineage', schema='reporting')
    op.drop_table('monthly_clinic_supply_performance', schema='reporting')
    op.rename_table('monthly_clinic_supply_performance_legacy', 'monthly_clinic_supply_performance', schema='reporting')
