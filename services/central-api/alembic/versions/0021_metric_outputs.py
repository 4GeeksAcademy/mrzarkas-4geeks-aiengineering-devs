"""Durable synthetic transformation output; not a monthly publication."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg

revision = '0021_metric_outputs'
down_revision = '0020_extraction_staging'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('pipeline_transformations',
        sa.Column('run_id', pg.UUID(as_uuid=True), sa.ForeignKey('reporting.pipeline_runs.run_id'), primary_key=True),
        sa.Column('calculation_version', sa.Text(), primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('input_hash', sa.Text(), nullable=False),
        sa.Column('snapshot_hash', sa.Text(), nullable=False),
        sa.Column('output_hash', sa.Text(), nullable=False),
        sa.Column('expected_rows', sa.Integer(), nullable=False),
        sa.Column('result', pg.JSONB(), nullable=False),
        sa.CheckConstraint('expected_rows>0', name='pipeline_transformations_rows'), schema='reporting')
    op.create_table('pipeline_run_outputs',
        sa.Column('run_id', pg.UUID(as_uuid=True), primary_key=True),
        sa.Column('calculation_version', sa.Text(), primary_key=True),
        sa.Column('clinic_id', sa.Text(), primary_key=True),
        sa.Column('month_start', sa.Date(), primary_key=True),
        sa.Column('country', sa.Text(), nullable=False),
        sa.Column('total_supply_cost', sa.Numeric(), nullable=False),
        sa.Column('supply_consumption_count', sa.Integer(), nullable=False),
        sa.Column('critical_stockout_count', sa.Integer(), nullable=False),
        sa.Column('expiry_risk_count', sa.Integer(), nullable=False),
        sa.Column('currency', sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(['run_id','calculation_version'], ['reporting.pipeline_transformations.run_id',
                                'reporting.pipeline_transformations.calculation_version']),
        sa.CheckConstraint("country IN ('US','UK') AND ((country='US' AND currency='USD') OR (country='UK' AND currency='GBP'))", name='pipeline_outputs_currency'),
        sa.CheckConstraint('supply_consumption_count>=0 AND critical_stockout_count>=0 AND expiry_risk_count>=0', name='pipeline_outputs_counts'),
        sa.CheckConstraint('EXTRACT(DAY FROM month_start)=1', name='pipeline_outputs_month'), schema='reporting')


def downgrade():
    if op.get_bind().scalar(sa.text('SELECT EXISTS(SELECT 1 FROM reporting.pipeline_transformations)')):
        raise RuntimeError('Metric output downgrade requires an empty QA transformation table')
    op.drop_table('pipeline_run_outputs', schema='reporting')
    op.drop_table('pipeline_transformations', schema='reporting')
