"""fix purchases table

Revision ID: 20251004_fix_purchases
Revises: 20251004_consolidate_schema
Create Date: 2025-10-04

"""

from alembic import op
import sqlalchemy as sa


# Révisions
revision = '20251004_fix_purchases'
down_revision = '20251004_consolidate_schema'
branch_labels = None
depends_on = None


def upgrade():
    # Renommer amount -> total_amount et ajouter created_at
    with op.batch_alter_table("purchases") as batch_op:
        batch_op.alter_column("amount", new_column_name="total_amount")
        batch_op.add_column(
            sa.Column("created_at", sa.DateTime, server_default=sa.func.current_timestamp())
        )


def downgrade():
    # Inverser : renommer total_amount -> amount et supprimer created_at
    with op.batch_alter_table("purchases") as batch_op:
        batch_op.alter_column("total_amount", new_column_name="amount")
        batch_op.drop_column("created_at")
