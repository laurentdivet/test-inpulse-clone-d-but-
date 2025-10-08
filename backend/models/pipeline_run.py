#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : PipelineRun
------------------------------------------------------------
Historique des exécutions du pipeline de prévision et de
synchronisation (ETL / ML).

Permet d’auditer les traitements automatiques :
nightly, hourly, manual, refresh_views, etc.

Chaque run peut être relié à plusieurs enregistrements
SalesForecast (prévisions agrégées générées par le modèle).
============================================================
"""

from __future__ import annotations
from datetime import datetime
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base  # ✅ Import absolu pour compatibilité Alembic


class PipelineRun(Base):
    """
    Représente une exécution complète du pipeline de traitement.
    Sert à auditer les jobs automatiques et à tracer les runs ML.
    """
    __tablename__ = "pipeline_runs"

    # ============================================================
    # 🧩 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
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
        comment="Statut courant du pipeline (RUNNING / OK / FAIL)",
    )

    started_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage du début du run",
    )

    ended_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime,
        nullable=True,
        comment="Horodatage de fin du run (renseigné à la complétion)",
    )

    duration_sec: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Durée totale du run en secondes",
    )

    log_file: Mapped[str | None] = mapped_column(
        sa.String(255),
        nullable=True,
        comment="Chemin du fichier log généré (ex: logs/run_15_manual_2025-10-06.log)",
    )

    triggered_by: Mapped[str | None] = mapped_column(
        sa.String(100),
        nullable=True,
        comment="Utilisateur, tâche planifiée ou processus ayant déclenché le run",
    )

    message: Mapped[str | None] = mapped_column(
        sa.Text,
        nullable=True,
        comment="Message final ou résumé d’exécution (succès / erreur)",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création de l’enregistrement",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        comment="Horodatage de dernière mise à jour",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    sales_forecasts: Mapped[list["SalesForecast"]] = relationship(
        "SalesForecast",
        back_populates="pipeline_run",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Prévisions agrégées générées par ce run de pipeline.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def mark_finished(
        self,
        success: bool = True,
        duration: float | None = None,
        message: str | None = None,
    ) -> None:
        """
        Marque la fin du run avec un statut et une durée optionnelle.
        Appelée à la fin des scripts de pipeline (forecast, refresh_views, etc.).
        """
        self.status = "OK" if success else "FAIL"
        self.ended_at = func.current_timestamp()
        if duration is not None:
            self.duration_sec = duration
        if message:
            self.message = message

    def as_dict(self) -> dict:
        """Retourne une version sérialisable (API / dashboard / audit)."""
        return {
            "id": self.id,
            "run_type": self.run_type,
            "status": self.status,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "duration_sec": self.duration_sec,
            "log_file": self.log_file,
            "triggered_by": self.triggered_by,
            "message": self.message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible (console / logs)
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<PipelineRun(id={self.id}, run_type='{self.run_type}', "
            f"status='{self.status}', started_at={self.started_at}, "
            f"ended_at={self.ended_at}, duration_sec={self.duration_sec}, "
            f"triggered_by='{self.triggered_by}')>"
        )
