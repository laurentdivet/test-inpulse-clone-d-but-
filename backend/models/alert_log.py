#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Modèle : AlertLog (Délice’Go / Inpulse-AI Clone v14.x STABLE)
-------------------------------------------------------------
Journalisation des alertes critiques :
 - pipeline (prévisions / exécutions)
 - commandes fournisseurs
 - inventaire

Compatible SQLAlchemy 2.x / MySQL 8.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.pipeline_run import PipelineRun
    from backend.models.supplier_order import SupplierOrder
    from backend.models.inventory_item import InventoryItem


class AlertLog(Base):
    """
    Table : alert_logs
    ------------------
    Stocke toutes les alertes générées par le pipeline, les
    commandes fournisseurs ou les articles d’inventaire.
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

    # ------------------------------------------------------------------
    # Colonnes principales
    # ------------------------------------------------------------------

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de l’alerte",
    )

    pipeline_run_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "pipeline_runs.id",
            name="fk_alertlog_pipeline_run",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Exécution du pipeline liée",
    )

    supplier_order_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "supplier_orders.id",
            name="fk_alertlog_supplier_order",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Commande fournisseur liée",
    )

    inventory_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "inventory_items.id",
            name="fk_alertlog_inventory_item",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Article d’inventaire concerné",
    )

    level: Mapped[str] = mapped_column(
        sa.Enum("INFO", "WARNING", "ERROR", "CRITICAL", name="alert_level_enum"),
        nullable=False,
        server_default=text("'INFO'"),
        comment="Niveau de gravité",
    )

    message: Mapped[str] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=False,
        comment="Message détaillé de l’alerte",
    )

    source: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Origine de l’alerte (module/script)",
    )

    resolved: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("0"),
        comment="0 = non résolu, 1 = résolu",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création",
    )

    resolved_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=True,
        comment="Horodatage de résolution",
    )

    # ------------------------------------------------------------------
    # Relations ORM
    # ------------------------------------------------------------------

    pipeline_run: Mapped[PipelineRun | None] = relationship(
        "PipelineRun",
        back_populates="alerts",
        lazy="selectin",
    )

    supplier_order: Mapped[SupplierOrder | None] = relationship(
        "SupplierOrder",
        back_populates="alerts",
        lazy="selectin",
    )

    inventory_item: Mapped[InventoryItem | None] = relationship(
        "InventoryItem",
        back_populates="alert_logs",
        lazy="selectin",
    )

    # ------------------------------------------------------------------
    # Méthodes utilitaires
    # ------------------------------------------------------------------

    def resolve(self) -> None:
        """Marque l’alerte comme résolue côté ORM."""
        self.resolved = True
        self.resolved_at = datetime.utcnow()

    # ------------------------------------------------------------------
    # Sérialisation
    # ------------------------------------------------------------------

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "pipeline_run_id": self.pipeline_run_id,
            "supplier_order_id": self.supplier_order_id,
            "inventory_item_id": self.inventory_item_id,
            "inventory_item_name": getattr(self.inventory_item, "name", None)
            if self.inventory_item
            else None,
            "level": self.level,
            "message": self.message,
            "source": self.source,
            "resolved": bool(self.resolved),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }

    # ------------------------------------------------------------------
    # Représentation lisible
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        preview = (
            f"{self.message[:60]}..."
            if self.message and len(self.message) > 60
            else self.message
        )
        return (
            f"<AlertLog(id={self.id}, level='{self.level}', resolved={self.resolved}, "
            f"pipeline_run_id={self.pipeline_run_id}, supplier_order_id={self.supplier_order_id}, "
            f"inventory_item_id={self.inventory_item_id}, msg='{preview}')>"
        )
