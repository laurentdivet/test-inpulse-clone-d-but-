#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🚨 Modèle : AlertLog (Délice’Go / Inpulse-AI Clone v10.3 Stable ✅)
------------------------------------------------------------
Journalise les alertes critiques, erreurs et anomalies
rencontrées pendant l’exécution des pipelines ou dans la gestion
des stocks, achats et production.

Relations :
 - PipelineRun → alerte générée par une exécution
 - SupplierOrder → alerte liée à une commande fournisseur
 - InventoryItem → alerte liée à un article de stock

Utilisé par :
 - log_pipeline.py
 - monitor_pipeline.py
 - dashboard_alerts
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class AlertLog(Base):
    """
    Table : alert_logs
    ------------------
    Stocke les alertes générées pendant l’exécution du pipeline,
    la gestion du stock ou des commandes fournisseurs.
    """

    __tablename__ = "alert_logs"
    __module__ = "backend.models.alert_log"

    __table_args__ = (
        sa.Index("ix_alertlog_level", "level"),
        sa.Index("ix_alertlog_created_at", "created_at"),
        sa.Index("ix_alertlog_pipeline_run_id", "pipeline_run_id"),
        sa.Index("ix_alertlog_supplier_order_id", "supplier_order_id"),
        sa.Index("ix_alertlog_inventory_item_id", "inventory_item_id"),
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
        comment="Exécution du pipeline à l’origine de l’alerte",
    )

    supplier_order_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("supplier_orders.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Commande fournisseur liée à cette alerte (optionnel)",
    )

    inventory_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("inventory_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Article d’inventaire concerné (optionnel)",
    )

    level: Mapped[str] = mapped_column(
        sa.Enum("INFO", "WARNING", "ERROR", "CRITICAL", name="alert_level_enum"),
        nullable=False,
        server_default=text("'INFO'"),
        comment="Niveau de gravité de l’alerte",
    )

    message: Mapped[str] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=False,
        comment="Message détaillé de l’alerte ou de l’erreur détectée",
    )

    source: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment=(
            "Nom du module ou script à l’origine de l’alerte "
            "(ex : run_pipeline, forecast_sales, stock_monitor)"
        ),
    )

    resolved: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("0"),
        comment="Indique si l’alerte a été résolue (0 = active, 1 = résolue)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création de l’alerte",
    )

    resolved_at: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=True,
        comment="Horodatage de résolution (si applicable)",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    pipeline_run: Mapped["PipelineRun | None"] = relationship(
        "PipelineRun",
        back_populates="alerts",
        lazy="selectin",
        doc="Exécution du pipeline à l’origine de l’alerte (si applicable).",
    )

    supplier_order: Mapped["SupplierOrder | None"] = relationship(
        "SupplierOrder",
        back_populates="alerts",
        lazy="selectin",
        doc="Commande fournisseur associée à cette alerte (facultatif).",
    )

    inventory_item: Mapped["InventoryItem | None"] = relationship(
        "InventoryItem",
        back_populates="alert_logs",  # ✅ cohérent avec InventoryItem.alert_logs
        lazy="selectin",
        doc="Article d’inventaire concerné par cette alerte (facultatif).",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def resolve(self) -> None:
        """Marque l’alerte comme résolue (utilisé dans monitor_pipeline)."""
        self.resolved = True
        self.resolved_at = func.current_timestamp()

    def as_dict(self) -> dict:
        """Retourne une représentation JSON complète pour API / dashboards."""
        return {
            "id": self.id,
            "pipeline_run_id": self.pipeline_run_id,
            "supplier_order_id": self.supplier_order_id,
            "inventory_item_id": self.inventory_item_id,
            "inventory_item_name": getattr(self.inventory_item, "name", None),
            "level": self.level,
            "message": self.message,
            "source": self.source,
            "resolved": bool(self.resolved),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        """Affichage lisible pour logs et console."""
        msg_preview = (
            f"{self.message[:60]}..." if self.message and len(self.message) > 60 else self.message
        )
        return (
            f"<AlertLog(id={self.id}, level='{self.level}', resolved={self.resolved}, "
            f"pipeline_run_id={self.pipeline_run_id}, supplier_order_id={self.supplier_order_id}, "
            f"inventory_item_id={self.inventory_item_id}, msg='{msg_preview}')>"
        )
