#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧾 Modèle : CustomerOrderItem (Délice’Go v11.1 Stable ✅)
------------------------------------------------------------
Représente un produit (MenuItem) associé à une commande client
(CustomerOrder). Chaque ligne contient :
 - un lien vers la commande client,
 - un produit du menu,
 - une quantité,
 - un prix unitaire et un total TTC.

🔗 Liens :
 - CustomerOrder → commande parent
 - MenuItem → produit du menu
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
    Détail des produits inclus dans une commande client.
    """

    __tablename__ = "customer_order_items"
    __module__ = "backend.models.customer_order_item"

    __table_args__ = (
        sa.Index("ix_customer_order_items_order_id", "order_id"),
        sa.Index("ix_customer_order_items_menu_item_id", "menu_item_id"),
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
        comment="Identifiant unique de la ligne de commande client",
    )

    order_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "customer_orders.id",
            name="fk_customer_order_items_order",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="FK vers la commande client associée",
    )

    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "menu_items.id",
            name="fk_customer_order_items_menu_item",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="FK vers le produit (MenuItem) concerné",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Quantité commandée",
    )

    unit_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Prix unitaire TTC (€)",
    )

    total_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Montant total TTC (qty × unit_price)",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la ligne",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de la ligne",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    order: Mapped["CustomerOrder"] = relationship(
        "CustomerOrder",
        back_populates="items",
        lazy="selectin",
        passive_deletes=True,
        doc="Commande parent à laquelle appartient cette ligne.",
    )

    menu_item: Mapped["MenuItem | None"] = relationship(
        "MenuItem",
        lazy="selectin",
        doc="Produit (MenuItem) associé à cette ligne.",
    )

    # ============================================================
    # ✅ Validations
    # ============================================================

    @validates("quantity")
    def _validate_quantity(self, key: str, value) -> int:
        """Quantité doit être >= 1."""
        if value is None or int(value) < 1:
            raise ValueError("❌ La quantité doit être supérieure ou égale à 1.")
        return int(value)

    @validates("unit_price", "total_price")
    def _validate_price(self, key: str, value) -> Decimal:
        """Convertit les montants en Decimal à deux décimales."""
        if value is None:
            return Decimal("0.00")
        if isinstance(value, (float, int)):
            value = Decimal(str(value))
        if not isinstance(value, Decimal):
            value = Decimal(str(value))
        return value.quantize(Decimal("0.01"))

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> Decimal:
        """Calcule le total TTC pour cette ligne."""
        total = Decimal(self.quantity or 0) * Decimal(self.unit_price or 0)
        self.total_price = total.quantize(Decimal("0.01"))
        return self.total_price

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une représentation JSON complète pour API ou Dashboard."""
        return {
            "id": self.id,
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "quantity": int(self.quantity or 0),
            "unit_price": float(self.unit_price or 0),
            "total_price": float(self.total_price or 0),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<CustomerOrderItem(id={self.id}, order_id={self.order_id}, "
            f"menu_item_id={self.menu_item_id}, qty={self.quantity}, "
            f"unit={self.unit_price}, total={self.total_price})>"
        )
