"""🚀 Unified final head (store + schema alignment)

Revision ID: 20251008_unified_final_head_store_schema_alignment
Revises: 20251008_final_schema_consolidation, 763af93896ca
Create Date: 2025-10-08 19:05:00
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "20251008_unified_final_head_store_schema_alignment"
down_revision: Union[str, Sequence[str]] = (
    "20251008_final_schema_consolidation",
    "763af93896ca",
)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Fusion finale de toutes les branches Alembic — aucune modification de schéma."""
    pass

def downgrade() -> None:
    """Pas de rollback spécifique."""
    pass
