"""Fix purchases table (use amount instead of total_amount)

Revision ID: 20251004_fix_purchases
Revises: 20251004_consolidate_schema
Create Date: 2025-10-04 18:25:00
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "20251004_fix_purchases"
down_revision: Union[str, None] = "20251004_consolidate_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- Correction purchases table ---
    with op.batch_alter_table("purchases", schema=None) as batch_op:
        # si jamais "total_amount" existe → renommer
        try:
            batch_op.alter_column("total_amount", new_column_name="amount",
                                  existing_type=sa.Float(),
                                  existing_nullable=False)
        except Exception:
            # sinon, s’assurer que "amount" existe
            batch_op.add_column(sa.Column("amount", sa.Float(), nullable=False))


def downgrade() -> None:
    # rollback = on remet "total_amount"
    with op.batch_alter_table("purchases", schema=None) as batch_op:
        try:
            batch_op.alter_column("amount", new_column_name="total_amount",
                                  existing_type=sa.Float(),
                                  existing_nullable=False)
        except Exception:
            pass
