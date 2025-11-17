#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modèle ORM : InventoryItem (Délice’Go v14.x STABLE)
--------------------------------------------------
Article d’inventaire :

 - matière première
 - emballage
 - produit semi-fini
 - produit fini

Compatible MySQL 8 + SQLAlchemy 2.x + Pipeline Stock.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from datetime import datetime
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.store import Store
    from backend.models.supplier_item import SupplierItem
    from backend.models.purchase import Purchase
    from backend.models.stock_movement import StockMovement
    from backend.models.alert_log import AlertLog
    from backend.models.inventory_audit_log import InventoryAuditLog


class InventoryItem(Base):
    """
    Table : inventory_items
    Article d'inventaire (aliment, emballage, semi-fini, produit fini).
    """

    __tablename__ = "inventory_items"
    __module__ = "backend.models.inventory_item"

    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_inventoryitem_name"),
        sa.UniqueConstraint("ean", name="uq_inventoryitem_ean"),
        sa.Index("ix_inventoryitem_category", "category"),
        sa.Index("ix_inventoryitem_store_id", "store_id"),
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
        comment="Identifiant unique de l'article d'inventaire",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        comment="Nom de l'article",
    )

    ean: Mapped[str | None] = mapped_column(
        sa.String(13, collation="utf8mb4_unicode_ci"),
        nullable=True,
        unique=True,
        comment="Code EAN (optionnel)",
    )

    category: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Catégorie (matière première, emballage...)",
    )

    reference_type: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Type de référence (ingredient, menu_item, etc.)",
    )

    reference_name: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Nom lisible de la référence liée",
    )

    unit: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'unit'"),
        comment="Unité de stock (kg, L, pièce...)",
    )

    unit_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Coût unitaire moyen",
    )

    quantity: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité en stock",
    )

    reorder_threshold: Mapped[Decimal | None] = mapped_column(
        sa.Numeric(12, 3),
        nullable=True,
        comment="Seuil de réassort",
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "stores.id",
            name="fk_inventory_item_store",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Magasin ou labo propriétaire du stock",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création",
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

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="inventory_items",
        lazy="selectin",
    )

    supplier_items: Mapped[list["SupplierItem"]] = relationship(
        "SupplierItem",
        back_populates="inventory_item",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="inventory_item",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    movements: Mapped[list["StockMovement"]] = relationship(
        "StockMovement",
        back_populates="item",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    alert_logs: Mapped[list["AlertLog"]] = relationship(
        "AlertLog",
        back_populates="inventory_item",
        lazy="selectin",
        cascade="save-update, merge",
    )

    audit_entries: Mapped[list["InventoryAuditLog"]] = relationship(
        "InventoryAuditLog",
        back_populates="inventory_item",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    # ============================================================
    # Utilitaires
    # ============================================================

    def compute_stock_value(self) -> float:
        try:
            return round(float(self.unit_price or 0) * float(self.quantity or 0), 2)
        except Exception:
            return 0.0

    def needs_reorder(self) -> bool:
        try:
            if self.reorder_threshold is None:
                return False
            return float(self.quantity or 0) < float(self.reorder_threshold or 0)
        except Exception:
            return False

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "ean": self.ean,
            "category": self.category,
            "reference_type": self.reference_type,
            "reference_name": self.reference_name,
            "unit": self.unit,
            "unit_price": float(self.unit_price or 0),
            "quantity": float(self.quantity or 0),
            "reorder_threshold": (
                float(self.reorder_threshold or 0) if self.reorder_threshold else None
            ),
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None) if self.store else None,
            "stock_value": self.compute_stock_value(),
            "needs_reorder": self.needs_reorder(),
            "created_at": (
                self.created_at.isoformat() if self.created_at else None
            ),
            "updated_at": (
                self.updated_at.isoformat() if self.updated_at else None
            ),
        }

    # ============================================================
    # Représentation
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<InventoryItem id={self.id} name='{self.name}' "
            f"unit='{self.unit}' qty={self.quantity} "
            f"price={self.unit_price} store={self.store_id}>"
        )
