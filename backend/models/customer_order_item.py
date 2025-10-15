#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Modèle : CustomerOrderItem (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Représente le détail d’une commande client (frontend public).

Chaque ligne relie :
 - une commande client (`customer_orders`)
 - un produit du menu (`menu_items`)
avec une quantité, un prix unitaire et un total ligne.

Contraintes MySQL :
 - fk_customerorderitem_order → customer_orders.id
 - fk_customerorderitem_menu  → menu_items.id
============================================================
"""

from __future__ import annotations
from datetime import datetime
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from backend.db import Base


class CustomerOrderItem(Base):
    """
    Table : customer_order_items
    ----------------------------
    Détail d’une commande client : un produit, sa quantité, son prix et son total.
    """

    __tablename__ = "customer_order_items"
    __module__ = "backend.models.customer_order_item"

    __table_args__ = (
        sa.ForeignKeyConstraint(
            ["order_id"], ["customer_orders.id"],
            name="fk_customerorderitem_order",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["menu_item_id"], ["menu_items.id"],
            name="fk_customerorderitem_menu",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        sa.Index("ix_customerorderitem_order_id", "order_id"),
        sa.Index("ix_customerorderitem_menu_item_id", "menu_item_id"),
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
        comment="Identifiant unique de l’item de commande client",
    )

    order_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        nullable=False,
        index=True,
        comment="FK → customer_orders.id (commande client associée)",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        nullable=False,
        index=True,
        comment="FK → menu_items.id (produit commandé)",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Quantité commandée pour ce produit",
    )

    unit_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Prix unitaire TTC du produit au moment de la commande (€)",
    )

    total_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Montant total TTC de cette ligne (qty × unit_price)",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d’ajout de l’item dans la commande",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de la ligne de commande",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    order: Mapped["CustomerOrder"] = relationship(
        "CustomerOrder",
        back_populates="items",
        lazy="selectin",
        passive_deletes=True,
        doc="Commande client à laquelle appartient cet item.",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="customer_order_items",
        lazy="selectin",
        passive_deletes=True,
        doc="Produit commandé associé à cet item.",
    )

    # ============================================================
    # ⚙️ Validation et calculs automatiques
    # ============================================================

    @validates("quantity")
    def _validate_quantity(self, key: str, value: int) -> int:
        """Valide que la quantité est positive."""
        if value is None or value <= 0:
            raise ValueError("❌ La quantité doit être supérieure à 0.")
        return int(value)

    @validates("unit_price")
    def _validate_unit_price(self, key: str, value) -> Decimal:
        """Convertit en Decimal et force 2 décimales."""
        if value is None:
            return Decimal("0.00")
        if isinstance(value, float):
            value = Decimal(str(value))
        if isinstance(value, int):
            value = Decimal(value)
        return value.quantize(Decimal("0.01"))

    def compute_total(self) -> Decimal:
        """Calcule le total TTC de la ligne (qty × unit_price) avec précision."""
        try:
            total = Decimal(self.quantity or 0) * (self.unit_price or Decimal("0.00"))
            return total.quantize(Decimal("0.01"))
        except Exception:
            return Decimal("0.00")

    def update_total(self) -> None:
        """Met à jour la colonne total_price selon la quantité et le prix unitaire."""
        self.total_price = self.compute_total()

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une représentation JSON complète de la ligne pour l’API publique."""
        return {
            "id": self.id,
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "quantity": int(self.quantity or 0),
            "unit_price": float(self.unit_price or 0.0),
            "total_price": float(self.total_price or 0.0),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        """Affichage lisible pour les logs / débogage."""
        return (
            f"<CustomerOrderItem(id={self.id}, order_id={self.order_id}, "
            f"menu_item_id={self.menu_item_id}, qty={self.quantity}, "
            f"unit_price={self.unit_price}, total={self.total_price})>"
        )
