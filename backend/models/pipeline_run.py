#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Modèle : PipelineRun (version harmonisée)
------------------------------------------------------------
Historique des exécutions du pipeline Inpulse-AI Clone.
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
    dataset → entraînement → prédiction → insertion DB.
    """

    __tablename__ = "pipeline_runs"
    __module__ = "backend.models.pipeline_run"

    __table_args__ = (
        sa.Index("ix_pipelinerun_status", "status"),
        sa.Index("ix_pipelinerun_type", "run_type"),
        sa.Index("ix_pipelinerun_created_at", "created_at"),
        {
            "mysql_engine": "InnoDB",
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
        comment="Type de run (nightly, incremental, manual, etc.)",
    )

    triggered_by: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Origine du déclenchement (cron, API, utilisateur...)",
    )

    status: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'PENDING'"),
        comment="Statut du run (PENDING, RUNNING, SUCCESS, FAILED)",
    )

    log_path: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Chemin du fichier log associé à ce run",
    )

    message: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Message ou erreur résumée du run",
    )

    # ============================================================
    # 🕓 Dates
    # ============================================================

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création du run",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour du run",
    )

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self):
        return (
            f"<PipelineRun(id={self.id}, run_type='{self.run_type}', "
            f"status='{self.status}', triggered_by='{self.triggered_by}')>"
        )
