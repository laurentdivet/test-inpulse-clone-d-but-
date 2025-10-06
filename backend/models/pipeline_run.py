"""
Modèle : PipelineRun
----------------------------------------
Historique des exécutions du pipeline de prévision et de synchronisation (ETL / ML).
Permet d’auditer les traitements automatiques : nightly, hourly, manual, refresh_views, etc.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column
from db import Base


class PipelineRun(Base):
    __tablename__ = "pipeline_runs"

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du run de pipeline",
    )

    run_type: Mapped[str] = mapped_column(
        sa.Enum("nightly", "hourly", "manual", "refresh_views", name="pipeline_run_type"),
        nullable=False,
        index=True,
        comment="Type d’exécution du pipeline (nightly / hourly / manual / refresh_views)",
    )

    status: Mapped[str] = mapped_column(
        sa.Enum("RUNNING", "OK", "FAIL", name="pipeline_run_status"),
        nullable=False,
        server_default="RUNNING",
        index=True,
        comment="Statut courant du pipeline (RUNNING, OK, FAIL)",
    )

    started_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage du début du run",
    )

    finished_at: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime,
        nullable=True,
        comment="Horodatage de fin du run (renseigné à la complétion)",
    )

    duration_seconds: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Durée totale du run en secondes",
    )

    log_file: Mapped[str | None] = mapped_column(
        sa.String(255),
        nullable=True,
        comment="Chemin du fichier log généré (ex: logs/pipeline_2025-10-06.log)",
    )

    triggered_by: Mapped[str | None] = mapped_column(
        sa.String(100),
        nullable=True,
        comment="Utilisateur, tâche planifiée ou processus ayant déclenché le run",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage d’insertion du log de run",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        comment="Horodatage de dernière mise à jour",
    )

    # === Méthodes utilitaires ===
    def mark_finished(self, success: bool = True, duration: float | None = None):
        """
        Marque la fin du run avec un statut et une durée optionnelle.
        Appelée à la fin des scripts de pipeline (forecast, refresh_views, etc.).
        """
        self.status = "OK" if success else "FAIL"
        self.finished_at = func.current_timestamp()
        if duration is not None:
            self.duration_seconds = duration

    def as_dict(self) -> dict:
        """Retourne une version simplifiée pour API, dashboard ou audit."""
        return {
            "id": self.id,
            "run_type": self.run_type,
            "status": self.status,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "duration_seconds": self.duration_seconds,
            "log_file": self.log_file,
            "triggered_by": self.triggered_by,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    # === Représentation lisible ===
    def __repr__(self) -> str:
        return (
            f"<PipelineRun(id={self.id}, run_type='{self.run_type}', status='{self.status}', "
            f"started_at={self.started_at}, finished_at={self.finished_at}, "
            f"duration={self.duration_seconds}, triggered_by='{self.triggered_by}')>"
        )
