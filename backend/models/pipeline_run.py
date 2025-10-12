#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Modèle : PipelineRun (version monitoring harmonisée)
------------------------------------------------------------
Journalise chaque exécution complète du pipeline Inpulse-AI Clone :
- Préparation du dataset
- Entraînement du modèle
- Génération des prédictions
- Insertion et rafraîchissement des dashboards

Ce modèle alimente le monitoring du pipeline :
  - Cron Health
  - Alertes (Slack/Discord/Email)
  - Tableaux de bord de performance
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column
from backend.db import Base


class PipelineRun(Base):
    """
    Table : pipeline_runs
    ---------------------
    Représente une exécution complète du pipeline :
    dataset → entraînement → prédiction → insertion → dashboard.
    """

    __tablename__ = "pipeline_runs"
    __module__ = "backend.models.pipeline_run"

    __table_args__ = (
        sa.Index("ix_pipelinerun_type", "run_type"),
        sa.Index("ix_pipelinerun_status", "status"),
        sa.Index("ix_pipelinerun_created_at", "created_at"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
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
        comment="Type de run : nightly, incremental, hourly, manual, etc.",
    )

    triggered_by: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Origine du déclenchement : cron, API, utilisateur, test, etc.",
    )

    status: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'PENDING'"),
        comment="Statut du run : PENDING, RUNNING, SUCCESS, FAILED, WARNING",
    )

    log_path: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Chemin du fichier de logs associé à ce run",
    )

    message: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Message de log, résumé ou erreur éventuelle",
    )

    duration_seconds: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Durée totale d’exécution du pipeline (en secondes)",
    )

    # ============================================================
    # 🕓 Horodatages
    # ============================================================

    start_time: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de début d’exécution du pipeline",
    )

    end_time: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime,
        nullable=True,
        comment="Horodatage de fin d’exécution du pipeline (si terminé)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de l’enregistrement",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour automatique du run",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def mark_running(self, session):
        """Met à jour le statut du run à RUNNING."""
        self.status = "RUNNING"
        self.start_time = func.now()
        session.add(self)
        session.commit()

    def mark_finished(self, session, success: bool, duration: float, message: str | None = None):
        """Met à jour le statut final du run."""
        self.status = "SUCCESS" if success else "FAILED"
        self.end_time = func.now()
        self.duration_seconds = duration
        if message:
            self.message = message
        session.add(self)
        session.commit()

    def as_dict(self):
        """Retourne un dictionnaire sérialisable du run."""
        return {
            "id": self.id,
            "run_type": self.run_type,
            "status": self.status,
            "triggered_by": self.triggered_by,
            "log_path": self.log_path,
            "message": self.message,
            "duration_seconds": self.duration_seconds,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        """Affichage lisible dans les logs, CLI et tests."""
        return (
            f"<PipelineRun(id={self.id}, run_type='{self.run_type}', "
            f"status='{self.status}', triggered_by='{self.triggered_by}', "
            f"duration={self.duration_seconds})>"
        )
