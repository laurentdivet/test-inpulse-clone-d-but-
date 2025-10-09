#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : PipelineRun (Inpulse-AI Clone)
------------------------------------------------------------
Journalise chaque exécution complète du pipeline :
 - nightly (cron planifié)
 - hourly (incrémental)
 - manual (exécution manuelle)
 - refresh_views (rafraîchissement SQL)

Utilisé par :
  - run_pipeline.py
  - log_pipeline.py
  - dashboard (vues SQL pipeline_runs)

100 % compatible MySQL (utf8mb4_unicode_ci)
============================================================
"""

from __future__ import annotations
from datetime import datetime, timezone
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base

# ============================================================
# 📚 Constantes de validation
# ============================================================
PIPELINE_RUN_TYPES = ("nightly", "hourly", "manual", "refresh_views")
PIPELINE_RUN_STATUS = ("running", "success", "failed")

# ============================================================
# 🧱 Modèle ORM principal
# ============================================================
class PipelineRun(Base):
    __tablename__ = "pipeline_runs"
    __table_args__ = (
        sa.CheckConstraint(f"run_type IN {PIPELINE_RUN_TYPES}", name="ck_pipeline_run_type"),
        sa.CheckConstraint(f"status IN {PIPELINE_RUN_STATUS}", name="ck_pipeline_run_status"),
        sa.Index("ix_pipeline_runs_type", "run_type"),
        sa.Index("ix_pipeline_runs_status", "status"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    # --------------------------------------------------------
    # 🆔 Identité
    # --------------------------------------------------------
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du run du pipeline",
    )

    # --------------------------------------------------------
    # ⚙️ Métadonnées d’exécution
    # --------------------------------------------------------
    run_type: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'manual'"),
        comment="Type du run : nightly | hourly | manual | refresh_views",
    )

    status: Mapped[str] = mapped_column(
        sa.String(20, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'running'"),
        comment="Statut : running | success | failed",
    )

    triggered_by: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Déclencheur : cron | system | ci | manual",
    )

    # --------------------------------------------------------
    # 🕓 Chronométrage
    # --------------------------------------------------------
    started_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de début du run",
    )

    ended_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime,
        nullable=True,
        comment="Horodatage de fin du run",
    )

    duration_seconds: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Durée totale du run en secondes",
    )

    # --------------------------------------------------------
    # 🧾 Logs et fichiers
    # --------------------------------------------------------
    log_file: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Chemin du fichier log principal",
    )

    log_messages: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Concaténation de messages internes du pipeline (log_run)",
    )

    attachments: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Fichiers associés au run (exports, rapports, audits)",
    )

    # --------------------------------------------------------
    # 🤖 Sorties du pipeline (artefacts générés)
    # --------------------------------------------------------
    dataset_path: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Chemin du dataset généré (prepare_dataset)",
    )

    model_path: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Chemin du modèle XGBoost sauvegardé (train_model)",
    )

    predictions_path: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Chemin du CSV de prévisions généré (predict_sales)",
    )

    # --------------------------------------------------------
    # 💬 Notes / Commentaires
    # --------------------------------------------------------
    note: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Commentaire ou message d’état final",
    )

    # --------------------------------------------------------
    # 🕒 Timestamps techniques
    # --------------------------------------------------------
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Création de l’enregistrement",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour automatique",
    )

    # --------------------------------------------------------
    # 🔗 Relations ORM
    # --------------------------------------------------------
    sales_forecasts: Mapped[list["SalesForecast"]] = relationship(
        "SalesForecast",
        back_populates="pipeline_run",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Prévisions agrégées générées par ce run.",
    )

    # --------------------------------------------------------
    # ⚙️ Méthodes utilitaires
    # --------------------------------------------------------
    def mark_finished(self, success: bool = True, duration: float | None = None, message: str | None = None) -> None:
        """Marque la fin du run avec un statut et message optionnels."""
        self.status = "success" if success else "failed"
        self.ended_at = datetime.now(timezone.utc)
        if duration is not None:
            self.duration_seconds = duration
        if message:
            self.note = message

    def as_dict(self) -> dict:
        """Retourne une version sérialisable pour API / dashboard."""
        return {
            "id": self.id,
            "run_type": self.run_type,
            "status": self.status,
            "triggered_by": self.triggered_by,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "duration_seconds": self.duration_seconds,
            "log_file": self.log_file,
            "note": self.note,
        }

    # --------------------------------------------------------
    # 🧾 Représentation lisible
    # --------------------------------------------------------
    def __repr__(self) -> str:
        return (
            f"<PipelineRun(id={self.id}, type='{self.run_type}', status='{self.status}', "
            f"started_at={self.started_at}, duration={self.duration_seconds}, triggered_by='{self.triggered_by}')>"
        )
