"""Durable observed expiry/rejections; existing records are never reconstructed."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0018_supply_observations'
down_revision = '0017_supply_outbox'
branch_labels = None
depends_on = None


def upgrade():
    op.drop_constraint('supply_outbox_type', 'telemetry_supply_outbox', type_='check')
    op.create_check_constraint('supply_outbox_type', 'telemetry_supply_outbox',
        "event_type IN ('inbound_order_created','outbound_order_created','stock_threshold_triggered','direct_stock_edit_rejected','supply_expiry_flagged')")
    op.create_table('telemetry_supply_expiry_scan',
        sa.Column('environment', sa.Text(), primary_key=True),
        sa.Column('country', sa.Text(), primary_key=True),
        sa.Column('cursor', postgresql.JSONB(), nullable=True),
        sa.Column('scan_day', sa.Date(), nullable=False),
        sa.Column('next_scan_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_complete_at', sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("country IN ('US','UK') AND environment IN ('development','test')", name='supply_expiry_scan_scope'))


def downgrade():
    # Only the disposable empty QA downgrade is authorized. The narrower CHECK
    # deliberately refuses to erase or ignore observations in a populated DB.
    op.drop_constraint('supply_outbox_type', 'telemetry_supply_outbox', type_='check')
    op.create_check_constraint('supply_outbox_type', 'telemetry_supply_outbox',
        "event_type IN ('inbound_order_created','outbound_order_created','stock_threshold_triggered')")
    op.drop_table('telemetry_supply_expiry_scan')
