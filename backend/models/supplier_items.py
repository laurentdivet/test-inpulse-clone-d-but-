#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : SupplierItem (harmonisé DB)
------------------------------------------------------------
Associe un fournisseur à un article d'inventaire (InventoryItem)
avec un tarif d'achat. Permet de gérer plusieurs tarifs fournisseurs
pour un même produit ou une même commande.
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class SupplierItem(Base):
    """
    Table : supplier_items
    ----------------------
    Lien entre un fournisseur, un article et une commande,
    incluant le prix unitaire et la quantité.
    """

    __tablename__ = "supplier_items"
    __table_args__ = (
        sa.Index("ix_supplier_items_supplier_id", "supplier_id"),
        sa.Index("ix_supplier_items_inventory_item_id", "inventory_item_id"),
        sa.Index("ix_supplier_items_order_id", "order_id"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la ligne fournisseur-article",
    )

    supplier_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Identifiant du fournisseur concerné",
    )

    inventory_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("inventory_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Identifiant de l'article d'inventaire concerné",
    )

    order_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("supplier_orders.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Référence de la commande fournisseur associée",
    )

    price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix unitaire d'achat HT",
    )

    currency: Mapped[str] = mapped_column(
        sa.String(10, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'EUR'"),
        comment="Devise du prix unitaire (ex : EUR, USD)",
    )

    quantity: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Quantité commandée ou référencée",
    )

    total_cost: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Coût total (prix × quantité)",
    )

    last_updated: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        comment="Date de dernière mise à jour de la ligne",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="supplier_items",
        lazy="joined",
        doc="Fournisseur associé à cette ligne de tarification.",
    )

    inventory_item: Mapped["InventoryItem"] = relationship(
        "InventoryItem",
        back_populates="supplier_items",
        lazy="joined",
        doc="Article d’inventaire fourni par ce fournisseur.",
    )

    order: Mapped["SupplierOrder"] = relationship(
        "SupplierOrder",
        back_populates="items",
        lazy="joined",
        doc="Commande fournisseur à laquelle appartient cette ligne, le cas échéant.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def compute_total_cost(self) -> float:
        """Recalcule le coût total de la ligne (prix × quantité)."""
        try:
            if self.price is not None and self.quantity is not None:
                self.total_cost = round(float(self.price) * float(self.quantity), 2)
            else:
                self.total_cost = 0.0
        except Exception:
            self.total_cost = 0.0
        return self.total_cost

    def as_dict(self) -> dict:
        """Retourne une représentation lisible pour API / dashboard."""
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "inventory_item_id": self.inventory_item_id,
            "order_id": self.order_id,
            "price": self.price,
            "quantity": self.quantity,
            "total_cost": self.total_cost or self.compute_total_cost(),
            "currency": self.currency,
            "supplier_name": getattr(self.supplier, "name", None),
            "item_name": getattr(self.inventory_item, "name", None),
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<SupplierItem(id={self.id}, supplier_id={self.supplier_id}, "
            f"inventory_item_id={self.inventory_item_id}, price={self.price}, "
            f"quantity={self.quantity}, total_cost={self.total_cost}, "
            f"currency='{self.currency}')>"
        )
