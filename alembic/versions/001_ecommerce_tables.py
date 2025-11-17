"""
============================================================
📦 Migration : Création tables e-commerce
------------------------------------------------------------
Tables pour le système de commande en ligne :
- orders : Commandes clients
- order_items : Détails des commandes
- delivery_slots : Créneaux de livraison
- stock_movements : Traçabilité stocks
- carts : Paniers temporaires
============================================================
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

revision = '001_ecommerce_tables'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # ============================================================
    # Table: orders (Commandes)
    # ============================================================
    op.create_table(
        'orders',
        sa.Column('id', mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True),
        sa.Column('order_number', sa.String(50), nullable=False, unique=True),
        sa.Column('customer_id', mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column('customer_email', sa.String(255), nullable=False),
        sa.Column('customer_name', sa.String(255), nullable=False),
        sa.Column('customer_phone', sa.String(50), nullable=True),
        
        # Montants
        sa.Column('subtotal', sa.Numeric(10, 2), nullable=False),
        sa.Column('tax_amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('delivery_fee', sa.Numeric(10, 2), default=0),
        sa.Column('total_amount', sa.Numeric(10, 2), nullable=False),
        
        # Livraison
        sa.Column('delivery_slot_id', mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column('delivery_address', sa.Text, nullable=False),
        sa.Column('delivery_city', sa.String(100), nullable=True),
        sa.Column('delivery_postal_code', sa.String(20), nullable=True),
        sa.Column('delivery_instructions', sa.Text, nullable=True),
        
        # États
        sa.Column('status', sa.Enum('pending', 'paid', 'preparing', 'ready', 'out_for_delivery', 'delivered', 'cancelled', name='order_status_enum'), default='pending'),
        sa.Column('payment_status', sa.Enum('pending', 'authorized', 'paid', 'failed', 'refunded', name='payment_status_enum'), default='pending'),
        sa.Column('payment_method', sa.String(50), nullable=True),
        sa.Column('payment_intent_id', sa.String(255), nullable=True),
        
        # Timestamps
        sa.Column('created_at', sa.DateTime, server_default=sa.func.current_timestamp()),
        sa.Column('paid_at', sa.DateTime, nullable=True),
        sa.Column('prepared_at', sa.DateTime, nullable=True),
        sa.Column('delivered_at', sa.DateTime, nullable=True),
        
        sa.ForeignKeyConstraint(['customer_id'], ['customers.customer_id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['delivery_slot_id'], ['delivery_slots.id'], ondelete='SET NULL'),
        
        mysql_engine='InnoDB',
        mysql_charset='utf8mb4',
        mysql_collate='utf8mb4_unicode_ci',
    )
    
    # Index pour orders
    op.create_index('idx_orders_status', 'orders', ['status'])
    op.create_index('idx_orders_customer_email', 'orders', ['customer_email'])
    op.create_index('idx_orders_created_at', 'orders', ['created_at'])
    op.create_index('idx_orders_payment_status', 'orders', ['payment_status'])
    
    # ============================================================
    # Table: order_items (Détails commandes)
    # ============================================================
    op.create_table(
        'order_items',
        sa.Column('id', mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True),
        sa.Column('order_id', mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column('menu_item_id', mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column('quantity', sa.Integer, nullable=False),
        sa.Column('unit_price', sa.Numeric(10, 2), nullable=False),
        sa.Column('total_price', sa.Numeric(10, 2), nullable=False),
        sa.Column('special_instructions', sa.Text, nullable=True),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.current_timestamp()),
        
        sa.ForeignKeyConstraint(['order_id'], ['orders.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['menu_item_id'], ['menu_items.menu_item_id'], ondelete='RESTRICT'),
        
        mysql_engine='InnoDB',
        mysql_charset='utf8mb4',
        mysql_collate='utf8mb4_unicode_ci',
    )
    
    op.create_index('idx_order_items_order_id', 'order_items', ['order_id'])
    op.create_index('idx_order_items_menu_item_id', 'order_items', ['menu_item_id'])
    
    # ============================================================
    # Table: delivery_slots (Créneaux livraison)
    # ============================================================
    op.create_table(
        'delivery_slots',
        sa.Column('id', mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True),
        sa.Column('date', sa.Date, nullable=False),
        sa.Column('time_start', sa.Time, nullable=False),
        sa.Column('time_end', sa.Time, nullable=False),
        sa.Column('max_orders', sa.Integer, default=10),
        sa.Column('current_orders', sa.Integer, default=0),
        sa.Column('is_available', sa.Boolean, default=True),
        sa.Column('store_id', mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.current_timestamp()),
        sa.Column('updated_at', sa.DateTime, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        
        sa.ForeignKeyConstraint(['store_id'], ['stores.store_id'], ondelete='CASCADE'),
        sa.UniqueConstraint('date', 'time_start', 'store_id', name='unique_delivery_slot'),
        
        mysql_engine='InnoDB',
        mysql_charset='utf8mb4',
        mysql_collate='utf8mb4_unicode_ci',
    )
    
    op.create_index('idx_delivery_slots_date', 'delivery_slots', ['date'])
    op.create_index('idx_delivery_slots_available', 'delivery_slots', ['is_available'])
    
    # ============================================================
    # Table: stock_movements (Mouvements stock)
    # ============================================================
    op.create_table(
        'stock_movements',
        sa.Column('id', mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True),
        sa.Column('menu_item_id', mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column('store_id', mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column('order_id', mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column('movement_type', sa.Enum('order', 'restock', 'adjustment', 'waste', name='movement_type_enum'), nullable=False),
        sa.Column('quantity_change', sa.Integer, nullable=False),
        sa.Column('previous_quantity', sa.Integer, nullable=True),
        sa.Column('new_quantity', sa.Integer, nullable=True),
        sa.Column('reason', sa.Text, nullable=True),
        sa.Column('user_id', mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.current_timestamp()),
        
        sa.ForeignKeyConstraint(['menu_item_id'], ['menu_items.menu_item_id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['store_id'], ['stores.store_id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['order_id'], ['orders.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        
        mysql_engine='InnoDB',
        mysql_charset='utf8mb4',
        mysql_collate='utf8mb4_unicode_ci',
    )
    
    op.create_index('idx_stock_movements_menu_item', 'stock_movements', ['menu_item_id'])
    op.create_index('idx_stock_movements_order_id', 'stock_movements', ['order_id'])
    op.create_index('idx_stock_movements_created_at', 'stock_movements', ['created_at'])
    
    # ============================================================
    # Table: carts (Paniers temporaires)
    # ============================================================
    op.create_table(
        'carts',
        sa.Column('id', mysql.BIGINT(unsigned=True), primary_key=True, autoincrement=True),
        sa.Column('session_id', sa.String(255), nullable=False, unique=True),
        sa.Column('customer_id', mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column('items', sa.JSON, nullable=False),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.current_timestamp()),
        sa.Column('updated_at', sa.DateTime, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        sa.Column('expires_at', sa.DateTime, nullable=True),
        
        sa.ForeignKeyConstraint(['customer_id'], ['customers.customer_id'], ondelete='CASCADE'),
        
        mysql_engine='InnoDB',
        mysql_charset='utf8mb4',
        mysql_collate='utf8mb4_unicode_ci',
    )
    
    op.create_index('idx_carts_session', 'carts', ['session_id'])
    op.create_index('idx_carts_customer', 'carts', ['customer_id'])

def downgrade():
    op.drop_table('carts')
    op.drop_table('stock_movements')
    op.drop_table('delivery_slots')
    op.drop_table('order_items')
    op.drop_table('orders')
