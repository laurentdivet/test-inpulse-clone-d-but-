"""
Modèle : PipelineRun
Historique des exécutions du pipeline de prévision et synchronisation (ETL / ML).
Permet d’auditer les traitements automatiques : nightly, hourly, manual, etc.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class PipelineRun(Base):
    __tablename__ = "pipeline_runs"

    # === Colonnes principales ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    run_type = sa.Column(
        sa.Enum("nightly", "hourly", "manual", "refresh_views", name="pipeline_run_type"),
        nullable=False,
        index=True,
        comment="Type d’exécution : nightly / hourly / manual / refresh_views",
    )

    status = sa.Column(
        sa.Enum("RUNNING", "OK", "FAIL", name="pipeline_run_status"),
        nullable=False,
        server_default="RUNNING",
        index=True,
        comment="Statut du pipeline : RUNNING, OK ou FAIL",
    )

    started_at = sa.Column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage du démarrage du run",
    )

    finished_at = sa.Column(
        sa.DateTime,
        nullable=True,
        comment="Horodatage de fin du run",
    )

    duration_seconds = sa.Column(
        sa.Float,
        nullable=True,
        comment="Durée totale de l’exécution en secondes",
    )

    log_file = sa.Column(
        sa.String(255),
        nullable=True,
        comment="Chemin du fichier de log généré lors du run (pour audit ou monitoring)",
    )

    triggered_by = sa.Column(
        sa.String(100),
        nullable=True,
        comment="Utilisateur ou processus ayant déclenché le run",
    )

    # === Méthodes utilitaires ===
    def mark_finished(self, success: bool, duration: float | None = None):
        """Marque la fin du run avec statut et durée."""
        self.status = "OK" if success else "FAIL"
        self.finished_at = func.current_timestamp()
        if duration is not None:
            self.duration_seconds = duration

    def __repr__(self):
        return (
            f"<PipelineRun(id={self.id}, run_type='{self.run_type}', "
            f"status='{self.status}', started_at={self.started_at}, "
            f"finished_at={self.finished_at}, duration={self.duration_seconds})>"
        )
