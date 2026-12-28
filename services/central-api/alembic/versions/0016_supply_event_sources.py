"""Add approved supply metadata and immutable movement snapshots; no backfill."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0016_supply_event_sources'
down_revision = '0015_telemetry_ingestion'
branch_labels = None
depends_on = None


def upgrade():
    for table in ('inventory_item', 'inventory_lot', 'inventory_movement'):
        op.add_column(table, sa.Column('expiry_date', sa.Date(), nullable=True))
    for table in ('inventory_item', 'inventory_movement'):
        op.add_column(table, sa.Column('product_category', sa.String(20), nullable=True))
        op.create_check_constraint(f'{table}_category', table,
            "product_category IS NULL OR product_category IN ('medication','ppe','consumable','equipment')")
    for column in (sa.Column('unit_cost', sa.Numeric(18, 6)), sa.Column('total_cost', sa.Numeric(38, 6)),
                   sa.Column('currency', sa.String(3)), sa.Column('department', sa.String(40)),
                   sa.Column('vendor_id', postgresql.UUID(as_uuid=True))):
        op.add_column('inventory_movement', column)
    op.create_check_constraint('inventory_movement_purchase', 'inventory_movement',
        "(unit_cost IS NULL AND total_cost IS NULL AND currency IS NULL) OR "
        "(kind='in' AND unit_cost IS NOT NULL AND total_cost IS NOT NULL AND currency IS NOT NULL AND "
        "unit_cost>=0 AND total_cost=abs(delta)*unit_cost AND "
        "((jurisdiction_key='US' AND currency='USD') OR (jurisdiction_key='UK' AND currency='GBP')))")
    op.create_check_constraint('inventory_movement_department', 'inventory_movement',
        "department IS NULL OR (kind='out' AND department IN ('general_consultation','chronic_care'))")
    op.create_check_constraint('inventory_movement_vendor', 'inventory_movement', "vendor_id IS NULL OR kind='in'")
    op.add_column('inventory_threshold_transition', sa.Column('stock_quantity', sa.BigInteger(), nullable=True))


def downgrade():
    op.drop_column('inventory_threshold_transition', 'stock_quantity')
    for constraint in ('inventory_movement_department', 'inventory_movement_purchase', 'inventory_movement_category', 'inventory_movement_vendor'):
        op.drop_constraint(constraint, 'inventory_movement', type_='check')
    op.drop_constraint('inventory_item_category', 'inventory_item', type_='check')
    for name in ('unit_cost', 'total_cost', 'currency', 'department', 'vendor_id', 'product_category', 'expiry_date'):
        op.drop_column('inventory_movement', name)
    op.drop_column('inventory_lot', 'expiry_date')
    op.drop_column('inventory_item', 'expiry_date')
    op.drop_column('inventory_item', 'product_category')
