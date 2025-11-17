#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modèle : SupplierItem (Délice’Go v14.x Stable)
----------------------------------------------
Association entre un fournisseur et un article d’inventaire,
incluant :

 - prix d’achat (unit_price)
 - MOQ (quantité minimale)
 - délai de livraison
 - devise
 - statut actif
 - relation avec Purchase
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
    from backend.models.inventory_item import InventoryItem
    from backend.models.purchase import Purchase


class SupplierItem(Base):
    """
    Table : supplier_items
    ----------------------
    Lien fournisseur ↔ article d’inventaire incluant :
      - prix unitaire
      - MOQ
      - devise
      - délais de livraison
    """

    __tablename__ = "supplier_items"
    __module__ = "backend.models.supplier_item"

    __table_args__ = (
        sa.UniqueConstraint(
            "supplier_id",
            "inventory_item_id",
            name="uq_supplieritem_supplier_inventory",
        ),
        sa.Index("ix_supplieritem_supplier_id", "supplier_id"),
        sa.Index("ix_supplieritem_inventory_item_id", "inventory_item_id"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # Identité
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="ID unique du lien fournisseur ↔ article",
    )

    # ============================================================
    # Références
    # ============================================================

    supplier_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "suppliers.id",
            name="fk_supplieritem_supplier",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="Fournisseur",
    )

    inventory_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "inventory_items.id",
            name="fk_supplieritem_inventory_item",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="Article d’inventaire fourni",
    )

    # ============================================================
    # Données commerciales
    # ============================================================

    unit_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Prix unitaire fournisseur (€)",
    )

    min_order_qty: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité minimale (MOQ)",
    )

    delivery_delay_days: Mapped[int | None] = mapped_column(
        sa.Integer,
        nullable=True,
        comment="Délai de livraison moyen (jours)",
    )

    currency: Mapped[str] = mapped_column(
        sa.String(10, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'EUR'"),
        comment="Devise (EUR par défaut)",
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="1 = actif, 0 = inactif",
    )

    # ============================================================
    # Métadonnées
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d’enregistrement",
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

    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="supplier_items",
        lazy="selectin",
    )

    inventory_item: Mapped["InventoryItem"] = relationship(
        "InventoryItem",
        back_populates="supplier_items",
        lazy="selectin",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="supplier_item",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None),
            "inventory_item_id": self.inventory_item_id,
            "inventory_item_name": getattr(self.inventory_item, "name", None),
            "unit_price": float(self.unit_price or 0.0),
            "min_order_qty": float(self.min_order_qty or 0.0),
            "delivery_delay_days": self.delivery_delay_days,
            "currency": self.currency,
            "is_active": bool(self.is_active),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # Représentation
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<SupplierItem(id={self.id}, supplier={self.supplier_id}, "
            f"item={self.inventory_item_id}, price={self.unit_price}, "
            f"currency='{self.currency}', active={self.is_active})>"
        )
