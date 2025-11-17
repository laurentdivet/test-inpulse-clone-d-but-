#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🏭 Modèle : ProductionBatch (Délice’Go v11.3 FINAL)
------------------------------------------------------------
Représente un lot de production dans le laboratoire :

 - produit fabriqué (MenuItem)
 - magasin/labo associé (Store)
 - quantité produite
 - coût total de production
 - consommation d’ingrédients (via BOM)
 - mouvements de stock générés automatiquement
 - date + traçabilité

Compatible SQLAlchemy 2.0 / MySQL 8
============================================================
"""

from __future__ import annotations
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.store import Store
    from backend.models.menu_item import MenuItem


class ProductionBatch(Base):
    """
    Table : production_batches
    --------------------------
    Lot de production d’un article fini (MenuItem).
    """

    __tablename__ = "production_batches"
    __module__ = "backend.models.production_batch"

    __table_args__ = (
        sa.Index("ix_productionbatch_store_id", "store_id"),
        sa.Index("ix_productionbatch_menu_item_id", "menu_item_id"),
        sa.Index("ix_productionbatch_created_at", "created_at"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du lot de production",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "stores.id",
            name="fk_productionbatch_store",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="Magasin/laboratoire où la production a été faite",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "menu_items.id",
            name="fk_productionbatch_menu_item",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="Produit fini fabriqué",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("0"),
        comment="Nombre d’unités produites",
    )

    total_cost: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Coût total de fabrication (€)",
    )

    notes: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Notes internes (opérateur, lot matière, etc.)",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage du lot de production",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière modification",
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="production_batches",
        lazy="selectin",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="production_batches",
        lazy="selectin",
    )

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def unit_cost(self) -> float:
        """Coût unitaire = total_cost / quantity."""
        try:
            if self.quantity <= 0:
                return 0.0
            return round(float(self.total_cost) / float(self.quantity), 4)
        except Exception:
            return 0.0

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "quantity": self.quantity,
            "total_cost": float(self.total_cost or 0.0),
            "unit_cost": self.unit_cost(),
            "notes": self.notes,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return (
            f"<ProductionBatch(id={self.id}, menu_item_id={self.menu_item_id}, "
            f"store_id={self.store_id}, qty={self.quantity}, cost={self.total_cost})>"
        )
