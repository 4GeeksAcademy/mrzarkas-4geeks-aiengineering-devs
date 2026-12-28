"""Transactional supply capture; no historical backfill or existing schema changes."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0017_supply_outbox'
down_revision = '0016_supply_event_sources'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('telemetry_supply_outbox',
        sa.Column('event_id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('environment', sa.Text(), nullable=False),
        sa.Column('country', sa.Text(), nullable=False),
        sa.Column('event_type', sa.Text(), nullable=False),
        sa.Column('payload', postgresql.JSONB(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('next_attempt_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('delivered_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('attempts', sa.Integer(), nullable=False),
        sa.Column('error_code', sa.Text(), nullable=True),
        sa.CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')", name='supply_outbox_scope'),
        sa.CheckConstraint("event_type IN ('inbound_order_created','outbound_order_created','stock_threshold_triggered')", name='supply_outbox_type'),
        sa.CheckConstraint("payload->>'eventId'=event_id::text AND payload->>'event_type'=event_type "
            "AND payload->>'schemaVersion'='1.4.0' AND payload->'properties'->>'country'=country "
            "AND payload->'properties'->>'jurisdiction'=country AND payload->'properties'->>'environment'=environment",
            name='supply_outbox_payload'),
        sa.CheckConstraint('attempts>=0', name='supply_outbox_attempts'))
    op.create_index('ix_supply_outbox_pending', 'telemetry_supply_outbox',
        ['environment', 'country', 'next_attempt_at', 'created_at', 'event_id'],
        postgresql_where=sa.text('delivered_at IS NULL'))


def downgrade():
    op.drop_table('telemetry_supply_outbox')
