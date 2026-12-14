"""Persist telemetry batches without changing business tables."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0014_telemetry_events'
down_revision = '0013_inventory_flows'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('telemetry_events',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('service', sa.Text(), nullable=False),
        sa.Column('event_type', sa.Text(), nullable=False),
        sa.Column('level', sa.Text(), nullable=False, server_default=sa.text("'info'")),
        sa.Column('value', sa.Numeric(), nullable=True),
        sa.Column('message', sa.Text(), nullable=True),
        sa.Column('tags', postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.CheckConstraint("level IN ('info','warn','error')", name='ck_telemetry_events_level'))
    op.create_index('ix_telemetry_events_timestamp', 'telemetry_events', ['timestamp'])
    op.create_index('ix_telemetry_events_event_type', 'telemetry_events', ['event_type'])
    op.create_index('ix_telemetry_events_tags', 'telemetry_events', ['tags'], postgresql_using='gin')


def downgrade():
    op.drop_table('telemetry_events')
