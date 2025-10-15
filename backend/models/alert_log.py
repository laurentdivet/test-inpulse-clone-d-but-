#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Modèle : AlertLog (Phase 9.17 - monitoring pipeline)
------------------------------------------------------------
Journalise les alertes critiques, erreurs et anomalies
rencontrées pendant l’exécution des pipelines.

Relations :
- PipelineRun (alerte générée par une exécution)
- SupplierOrder (alerte liée à une commande fournisseur)
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class AlertLog(Base):
    """
    Table : alert_logs
    ------------------
    Stocke les alertes générées pendant l’exécution du pipeline
    (échec de job, anomalie de données, dépassement de seuil...).
    """

    __tablename__ = "alert_logs"
    __module__ = "backend.models.alert_log"

    __table_args__ = (
        sa.Index("ix_alertlog_level", "level"),
        sa.Index("ix_alertlog_created_at", "created_at"),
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
        comment="Identifiant unique de l’alerte",
    )

    pipeline_run_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("pipeline_runs.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="PipelineRun à l’origine de l’alerte (facultatif)",
    )

    supplier_order_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("supplier_orders.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Commande fournisseur liée à cette alerte (facultatif)",
    )

    level: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'INFO'"),
        comment="Niveau d’alerte (INFO, WARNING, ERROR, CRITICAL)",
    )

    message: Mapped[str] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=False,
        comment="Message détaillé de l’alerte ou de l’erreur",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="Horodatage de création de l’alerte",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    # Lien vers le pipeline run à l’origine de l’alerte
    pipeline_run: Mapped["PipelineRun"] = relationship(
        "PipelineRun",
        back_populates="alerts",
        lazy="joined",
        doc="Lien vers l’exécution du pipeline à l’origine de l’alerte.",
    )

    # Lien vers la commande fournisseur concernée
    supplier_order: Mapped["SupplierOrder"] = relationship(
        "SupplierOrder",
        back_populates="alerts",
        lazy="selectin",
        doc="Lien optionnel vers la commande fournisseur associée à cette alerte.",
    )

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self):
        msg_preview = (self.message[:40] + "...") if self.message else "—"
        return (
            f"<AlertLog(id={self.id}, level={self.level}, "
            f"pipeline_run_id={self.pipeline_run_id}, "
            f"supplier_order_id={self.supplier_order_id}, "
            f"msg='{msg_preview}')>"
        )
