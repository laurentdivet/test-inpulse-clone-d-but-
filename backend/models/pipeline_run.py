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

Ce modèle alimente le suivi du pipeline (cron health, logs, alertes).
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
    Représente un run complet du pipeline de prévision :
    dataset → entraînement → prédiction → insertion DB → dashboard.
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
        comment="Type de run : nightly, incremental, manual, etc.",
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
        comment="Message de log ou résumé d’erreur éventuel",
    )

    duration_seconds: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Durée totale du run (en secondes)",
    )

    # ============================================================
    # 🕓 Dates
    # ============================================================

    start_time: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de début du run",
    )

    end_time: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime,
        nullable=True,
        comment="Horodatage de fin du run (si terminé)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création de l’enregistrement",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Horodatage de la dernière mise à jour du run",
    )

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<PipelineRun(id={self.id}, run_type='{self.run_type}', "
            f"status='{self.status}', triggered_by='{self.triggered_by}', "
            f"duration={self.duration_seconds})>"
        )
