#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modèle : Purchase (Délice’Go v14.x — ORM Stable)
------------------------------------------------
Ligne d'achat fournisseur, associée à :
 - Supplier
 - SupplierOrder
 - SupplierItem
 - InventoryItem
 - Store
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from datetime import datetime
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text

# Base ORM unique
from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.supplier import Supplier
    from backend.models.supplier_order import SupplierOrder
    from backend.models.supplier_item import SupplierItem
    from backend.models.inventory_item import InventoryItem
    from backend.models.store import Store


class Purchase(Base):
    """
    Table : purchases
    -----------------
    Ligne de réception / facturation d'une commande fournisseur.
    """

    __tablename__ = "purchases"
    __module__ = "backend.models.purchase"

    __table_args__ = (
        sa.Index("ix_purchase_supplier_id", "supplier_id"),
        sa.Index("ix_purchase_supplier_order_id", "supplier_order_id"),
        sa.Index("ix_purchase_supplier_item_id", "supplier_item_id"),
        sa.Index("ix_purchase_inventory_item_id", "inventory_item_id"),
        sa.Index("ix_purchase_store_id", "store_id"),
        sa.Index("ix_purchase_purchase_date", "purchase_date"),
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
        comment="Identifiant unique de la ligne d'achat",
    )

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "suppliers.id",
            name="fk_purchase_supplier",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Fournisseur concerné",
    )

    supplier_order_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "supplier_orders.id",
            name="fk_purchase_supplier_order",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Commande fournisseur liée (optionnelle)",
    )

    supplier_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "supplier_items.id",
            name="fk_purchase_supplier_item",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Article fournisseur concerné (optionnel)",
    )

    inventory_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "inventory_items.id",
            name="fk_purchase_inventory_item",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Article d'inventaire associé (si existant)",
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "stores.id",
            name="fk_purchase_store",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Magasin / labo ayant reçu la marchandise",
    )

    quantity: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité reçue (unité définie par l'article)",
    )

    unit_cost: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Coût unitaire HT",
    )

    total_cost: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Coût total HT",
    )

    purchase_date: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de réception / facturation de l'achat",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la ligne d'achat",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour",
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    supplier: Mapped["Supplier | None"] = relationship(
        "Supplier",
        back_populates="purchases",
        lazy="selectin",
    )

    supplier_order: Mapped["SupplierOrder | None"] = relationship(
        "SupplierOrder",
        back_populates="purchases",
        lazy="selectin",
    )

    supplier_item: Mapped["SupplierItem | None"] = relationship(
        "SupplierItem",
        back_populates="purchases",
        lazy="selectin",
    )

    inventory_item: Mapped["InventoryItem | None"] = relationship(
        "InventoryItem",
        back_populates="purchases",
        lazy="selectin",
    )

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="purchases",
        lazy="selectin",
    )

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def compute_total_cost(self) -> float:
        """Recalcule le total de l'achat (HT) à partir de quantity et unit_cost."""
        try:
            q = Decimal(self.quantity or 0)
            u = Decimal(self.unit_cost or 0)
            total = (q * u).quantize(Decimal("0.01"))
            self.total_cost = total
            return float(total)
        except Exception:
            self.total_cost = Decimal("0.00")
            return 0.0

    def as_dict(self) -> dict:
        """Format simplifié pour API / Dashboard."""
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None)
            if self.supplier else None,
            "supplier_order_id": self.supplier_order_id,
            "supplier_item_id": self.supplier_item_id,
            "inventory_item_id": self.inventory_item_id,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None)
            if self.store else None,
            "quantity": float(self.quantity or 0),
            "unit_cost": float(self.unit_cost or 0),
            "total_cost": float(self.total_cost or 0),
            "purchase_date": self.purchase_date.isoformat() if self.purchase_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<Purchase(id={self.id}, supplier_id={self.supplier_id}, "
            f"supplier_order_id={self.supplier_order_id}, "
            f"supplier_item_id={self.supplier_item_id}, "
            f"inventory_item_id={self.inventory_item_id}, qty={self.quantity}, "
            f"unit_cost={self.unit_cost}, total_cost={self.total_cost})>"
        )
