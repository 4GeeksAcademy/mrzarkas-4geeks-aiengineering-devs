"""Add durable event identity without altering or backfilling historical events."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0015_telemetry_ingestion'
down_revision = '0014_telemetry_events'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('telemetry_ingestion',
        sa.Column('event_id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('record_id', postgresql.UUID(as_uuid=True), nullable=False, unique=True),
        sa.Column('content_hash', sa.Text(), nullable=False),
        sa.Column('received_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['record_id'], ['telemetry_events.id'],
                                deferrable=True, initially='DEFERRED'))


def downgrade():
    op.drop_table('telemetry_ingestion')
