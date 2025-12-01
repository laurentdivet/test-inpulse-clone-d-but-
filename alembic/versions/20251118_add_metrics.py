"""Add metrics column to pipeline_runs

Revision ID: 20251118_add_metrics
Revises: 
Create Date: 2025-11-18

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision = '20251118_add_metrics'
down_revision = None  # Mettre l'ID de la dernière migration existante
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Ajoute la colonne metrics (JSON) à pipeline_runs."""
    
    op.add_column(
        'pipeline_runs',
        sa.Column(
            'metrics',
            sa.JSON(),
            nullable=True,
            comment='Métriques de qualité : RMSE, MAE, MAPE, R² (JSON)'
        )
    )


def downgrade() -> None:
    """Retire la colonne metrics."""
    
    op.drop_column('pipeline_runs', 'metrics')
