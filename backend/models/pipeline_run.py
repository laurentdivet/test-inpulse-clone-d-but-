#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧠 Modèle : PipelineRun (v1.0 backend stable)
------------------------------------------------------------
Journalise chaque exécution complète du pipeline :
préparation du dataset, entraînement du modèle, prévision, etc.
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class PipelineRun(Base):
    """
    Table : pipeline_runs
    ----------------------
    Journalise chaque exécution du pipeline (Inpulse-AI Clone).
    """

    __tablename__ = "pipeline_runs"
    __module__ = "backend.models.pipeline_run"
    __table_args__ = (
        sa.Index("ix_pipelinerun_type", "run_type"),
        sa.Index("ix_pipelinerun_status", "status"),
        sa.Index("ix_pipelinerun_started_at", "started_at"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du run du pipeline",
    )

    run_type: Mapped[str] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=False,
        comment="Type de run (manual, nightly, incremental, etc.)",
    )

    status: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        default="pending",
        comment="Statut du run : pending, running, success, failed",
    )

    triggered_by: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Origine du déclenchement (cron, manual, api, test, etc.)",
    )

    started_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage du début d’exécution",
    )

    ended_at: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime,
        nullable=True,
        comment="Horodatage de fin d’exécution (null si en cours)",
    )

    duration_seconds: Mapped[int | None] = mapped_column(
        sa.Integer,
        nullable=True,
        comment="Durée totale d’exécution (en secondes)",
    )

    log_file: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Chemin du fichier de logs généré par le pipeline",
    )

    log_messages: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Logs ou messages associés à l’exécution",
    )

    attachments: Mapped[dict | None] = mapped_column(
        sa.JSON,
        nullable=True,
        comment="Métadonnées supplémentaires ou fichiers associés",
    )

    dataset_path: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Chemin du dataset utilisé pour cette exécution",
    )

    model_path: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Chemin du modèle entraîné utilisé pour la prévision",
    )

    predictions_path: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Chemin du fichier de prévisions généré",
    )

    note: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Notes ou remarques liées à l’exécution",
    )

    # ============================================================
    # 🔁 Relations
    # ============================================================
    sales_forecasts = relationship(
        "SalesForecast",
        back_populates="pipeline_run",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def as_dict(self) -> dict:
        """Retourne une représentation sérialisable du run."""
        return {
            "id": self.id,
            "run_type": self.run_type,
            "status": self.status,
            "triggered_by": self.triggered_by,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "duration_seconds": self.duration_seconds,
            "log_file": self.log_file,
            "log_messages": self.log_messages,
            "dataset_path": self.dataset_path,
            "model_path": self.model_path,
            "predictions_path": self.predictions_path,
            "note": self.note,
        }

    def __repr__(self) -> str:
        return (
            f"<PipelineRun(id={self.id}, run_type='{self.run_type}', "
            f"status='{self.status}', started_at={self.started_at}, "
            f"ended_at={self.ended_at})>"
        )
