#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : Purchase (harmonisé DB + ORM stable ✅)
------------------------------------------------------------
Représente une ligne d'achat fournisseur.

Chaque ligne d'achat est associée à :
 - un fournisseur (Supplier)
 - une commande fournisseur (SupplierOrder)
 - un article fournisseur (SupplierItem)
 - un article d'inventaire (InventoryItem)
 - un magasin (Store)
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Purchase(Base):
    """
    Table : purchases
    -----------------
    Réceptions d'achats (ligne d'achat) liées à un fournisseur,
    éventuellement à une commande fournisseur, un article et un magasin.
    """

    __tablename__ = "purchases"
    __module__ = "backend.models.purchase"

    __table_args__ = (
        sa.Index("ix_purchases_supplier_id", "supplier_id"),
        sa.Index("ix_purchases_supplier_order_id", "supplier_order_id"),
        sa.Index("ix_purchases_supplier_item_id", "supplier_item_id"),
        sa.Index("ix_purchases_inventory_item_id", "inventory_item_id"),
        sa.Index("ix_purchases_store_id", "store_id"),
        sa.Index("ix_purchases_purchase_date", "purchase_date"),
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
        comment="Identifiant unique de la ligne d'achat",
    )

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Fournisseur facturant la ligne d'achat",
    )

    supplier_order_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("supplier_orders.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Commande fournisseur d'origine (optionnelle)",
    )

    supplier_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("supplier_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Article fournisseur concerné (optionnel)",
    )

    inventory_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("inventory_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Article d'inventaire concerné (si applicable)",
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Magasin recevant la commande (optionnel)",
    )

    quantity: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Quantité reçue lors de l'achat",
    )

    unit_cost: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Coût unitaire d'achat HT",
    )

    total_cost: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Coût total de la ligne d'achat HT",
    )

    purchase_date: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="Date de réception ou de facturation de l'achat",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="Date de création de l'enregistrement",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour de l'enregistrement",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="purchases",
        lazy="joined",
        doc="Fournisseur facturant la ligne d'achat.",
    )

    supplier_order: Mapped["SupplierOrder"] = relationship(
        "SupplierOrder",
        back_populates="purchases",
        lazy="joined",
        doc="Commande fournisseur liée à cette ligne d'achat (si existante).",
    )

    supplier_item: Mapped["SupplierItem"] = relationship(
        "SupplierItem",
        back_populates="purchases",
        lazy="joined",
        doc="Article fournisseur concerné (si existant).",
    )

    inventory_item: Mapped["InventoryItem"] = relationship(
        "InventoryItem",
        back_populates="purchases",
        lazy="selectin",
        doc="Article d'inventaire correspondant (si applicable).",
    )

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="purchases",
        lazy="joined",
        doc="Magasin recevant la commande (si applicable).",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def compute_total_cost(self) -> float:
        """Calcule le coût total (HT) de la ligne d'achat."""
        self.total_cost = round((self.unit_cost or 0.0) * (self.quantity or 0.0), 2)
        return self.total_cost

    def as_dict(self) -> dict:
        """Retourne une représentation simplifiée pour API / dashboard."""
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None),
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "quantity": self.quantity,
            "unit_cost": self.unit_cost,
            "total_cost": self.total_cost,
            "purchase_date": self.purchase_date.isoformat() if self.purchase_date else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<Purchase(id={self.id}, supplier_id={self.supplier_id}, "
            f"supplier_order_id={self.supplier_order_id}, inventory_item_id={self.inventory_item_id}, "
            f"qty={self.quantity}, unit_cost={self.unit_cost}, total={self.total_cost})>"
        )
