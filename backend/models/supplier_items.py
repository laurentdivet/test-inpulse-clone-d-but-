#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🤝 Modèle : SupplierItem (harmonisé DB + ORM stable)
------------------------------------------------------------
Table d’association entre un fournisseur (Supplier) et un
article d’inventaire (InventoryItem), avec prix, délais, etc.
Chaque SupplierItem peut aussi être référencé dans les achats
(Purchase) réalisés auprès du fournisseur.
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text
from backend.db import Base


class SupplierItem(Base):
    """
    Table : supplier_items
    ----------------------
    Association entre un fournisseur et un article d’inventaire,
    avec informations de prix, délais et quantités minimales.
    """

    __tablename__ = "supplier_items"
    __module__ = "backend.models.supplier_items"
    __table_args__ = (
        sa.UniqueConstraint(
            "supplier_id",
            "inventory_item_id",
            name="uq_supplieritem_supplier_inventory"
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
    # 🧱 Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du lien fournisseur ↔ article",
    )

    supplier_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Fournisseur associé à cet article",
    )

    inventory_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("inventory_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Article d’inventaire proposé par le fournisseur",
    )

    unit_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0"),
        comment="Prix unitaire fournisseur (€)",
    )

    min_order_qty: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Quantité minimale de commande (ex: carton de 10)",
    )

    delivery_delay_days: Mapped[int | None] = mapped_column(
        sa.Integer,
        nullable=True,
        comment="Délai moyen de livraison en jours",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d’ajout de l’article chez ce fournisseur",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de ce lien fournisseur/article",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="supplier_items",
        lazy="selectin",
        doc="Fournisseur associé à cet article.",
    )

    inventory_item: Mapped["InventoryItem"] = relationship(
        "InventoryItem",
        back_populates="supplier_items",
        lazy="selectin",
        doc="Article d’inventaire fourni par ce fournisseur.",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="supplier_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Achats effectués auprès de ce fournisseur pour cet article.",
    )

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self):
        return (
            f"<SupplierItem(id={self.id}, supplier_id={self.supplier_id}, "
            f"inventory_item_id={self.inventory_item_id}, price={self.unit_price})>"
        )
