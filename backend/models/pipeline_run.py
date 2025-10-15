#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Modèle : PipelineRun (version monitoring harmonisée ✅)
------------------------------------------------------------
Journalise chaque exécution complète du pipeline Inpulse-AI Clone :
- Préparation du dataset
- Entraînement du modèle
- Génération des prédictions
- Insertion et rafraîchissement des dashboards

Ce modèle alimente le monitoring :
  - Cron Health
  - Alertes (Slack / Discord / Email)
  - Tableaux de bord de performance
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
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
    # 👤 Référence utilisateur (clé étrangère explicite)
    # ============================================================

    user_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("users.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Utilisateur ayant déclenché le pipeline (si applicable)",
    )

    # ============================================================
    # 🕓 Horodatages
    # ============================================================

    start_time: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="Horodatage de début d’exécution du pipeline",
    )

    end_time: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=True,
        comment="Horodatage de fin d’exécution du pipeline (si terminé)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="Date de création de l’enregistrement",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour automatique du run",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    user: Mapped["User"] = relationship(
        "User",
        back_populates="pipeline_runs",
        lazy="joined",
        doc="Utilisateur ayant lancé ce run (s’il existe).",
    )

    alerts: Mapped[list["AlertLog"]] = relationship(
        "AlertLog",
        back_populates="pipeline_run",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Alertes ou erreurs associées à ce run de pipeline.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def mark_running(self, session):
        """Marque le run comme en cours d’exécution."""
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

    def log_alert(self, session, level: str, message: str):
        """
        Crée une alerte liée à ce run.
        Exemple : self.log_alert(session, 'ERROR', 'Échec de prédiction')
        """
        from backend.models.alert_log import AlertLog  # import local pour éviter les boucles
        alert = AlertLog(pipeline_run_id=self.id, level=level, message=message)
        session.add(alert)
        session.commit()
        return alert

    def as_dict(self) -> dict:
        """Retourne un dictionnaire sérialisable du run."""
        return {
            "id": self.id,
            "run_type": self.run_type,
            "status": self.status,
            "triggered_by": self.triggered_by,
            "log_path": self.log_path,
            "message": self.message,
            "duration_seconds": self.duration_seconds,
            "user_id": self.user_id,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<PipelineRun(id={self.id}, run_type='{self.run_type}', "
            f"status='{self.status}', triggered_by='{self.triggered_by}', "
            f"user_id={self.user_id}, duration={self.duration_seconds})>"
        )
