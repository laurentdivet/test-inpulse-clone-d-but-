"""add log_file column to pipeline_runs

Revision ID: add_log_file_to_pipeline_runs
Revises: <ta_revision_précédente>
Create Date: 2025-10-08 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# Identifiants de migration
revision = "add_log_file_to_pipeline_runs"
down_revision = "<ta_revision_précédente>"  # ⚠️ à remplacer par l'ID de la migration précédente
branch_labels = None
depends_on = None


def upgrade():
    """Ajoute la colonne log_file dans pipeline_runs."""
    with op.batch_alter_table("pipeline_runs") as batch_op:
        batch_op.add_column(sa.Column("log_file", sa.String(length=255), nullable=True))
    print("✅ Colonne 'log_file' ajoutée à la table pipeline_runs.")


def downgrade():
    """Supprime la colonne log_file."""
    with op.batch_alter_table("pipeline_runs") as batch_op:
        batch_op.drop_column("log_file")
    print("🗑️ Colonne 'log_file' supprimée de pipeline_runs.")
