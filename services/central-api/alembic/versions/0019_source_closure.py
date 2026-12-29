"""Synthetic source closure manifests, without reporting or source mutation."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0019_source_closure'
down_revision = '0018_supply_observations'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('telemetry_source_closure',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('environment', sa.Text(), nullable=False),
        sa.Column('country', sa.Text(), nullable=False),
        sa.Column('period_start', sa.DateTime(timezone=True), nullable=False),
        sa.Column('period_end', sa.DateTime(timezone=True), nullable=False),
        sa.Column('snapshot_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('input_hash', sa.Text(), nullable=False),
        sa.Column('status', sa.Text(), nullable=False),
        sa.Column('result', postgresql.JSONB(), nullable=False),
        sa.CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')", name='source_closure_scope'),
        sa.CheckConstraint("status IN ('Complete','Incomplete')", name='source_closure_status'),
        sa.CheckConstraint('period_start < period_end', name='source_closure_period'))
    op.create_index('ix_source_closure_period', 'telemetry_source_closure',
                    ['environment', 'country', 'period_start', 'snapshot_at'])


def downgrade():
    # Only an empty disposable QA database may lose the auxiliary table.
    if op.get_bind().scalar(sa.text('SELECT EXISTS(SELECT 1 FROM telemetry_source_closure)')):
        raise RuntimeError('Source closure downgrade requires an empty manifest table')
    op.drop_table('telemetry_source_closure')
