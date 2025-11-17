#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
🧾 Modèle ORM : CustomerOrderItem – Délice’Go v14.x FULL STABLE
------------------------------------------------------------
Ligne d'une commande client e-commerce (CustomerOrder).

Caractéristiques :
 - Quantité ≥ 1 (validation stricte)
 - Prix unitaire TTC au moment de l'achat
 - Total TTC calculé automatiquement
 - Compatible SQLAlchemy 2.0 + MySQL 8
 - Aligné avec MenuItem & OrderItem
============================================================
"""

from __future__ import annotations

from decimal import Decimal
from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.customer_order import CustomerOrder
    from backend.models.menu_item import MenuItem


class CustomerOrderItem(Base):
    """
    Table : customer_order_items
    Contenu d'une commande e-commerce.
    """

    __tablename__ = "customer_order_items"
    __module__ = "backend.models.customer_order_item"

    __table_args__ = (
        sa.Index("ix_customerorderitem_order", "order_id"),
        sa.Index("ix_customerorderitem_menuitem", "menu_item_id"),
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
        comment="ID unique de la ligne",
    )

    order_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "customer_orders.id",
            name="fk_customerorderitem_order",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="Commande parente (CustomerOrder)",
    )

    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "menu_items.id",
            name="fk_customerorderitem_menuitem",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Produit commandé",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Quantité commandée (≥ 1)",
    )

    unit_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Prix unitaire TTC",
    )

    total_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Total TTC (auto = quantity × unit_price)",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la ligne",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour",
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    order: Mapped["CustomerOrder"] = relationship(
        "CustomerOrder",
        back_populates="items",
        lazy="selectin",
        passive_deletes=True,
    )

    menu_item: Mapped["MenuItem | None"] = relationship(
        "MenuItem",
        back_populates="customer_order_items",
        lazy="selectin",
        passive_deletes=True,
    )

    # ============================================================
    # Validations
    # ============================================================

    @validates("quantity")
    def _validate_quantity(self, key: str, value) -> int:
        if value is None or int(value) < 1:
            raise ValueError("La quantité doit être supérieure ou égale à 1.")
        return int(value)

    @validates("unit_price", "total_price")
    def _validate_money(self, key: str, value) -> Decimal:
        if value is None:
            return Decimal("0.00")
        if not isinstance(value, Decimal):
            value = Decimal(str(value))
        return value.quantize(Decimal("0.01"))

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> Decimal:
        """Calcule total_price = quantity × unit_price."""
        total = (Decimal(self.quantity) * Decimal(self.unit_price)).quantize(
            Decimal("0.01")
        )
        self.total_price = total
        return total

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None)
            if self.menu_item else None,
            "quantity": self.quantity,
            "unit_price": float(self.unit_price or 0.0),
            "total_price": float(self.total_price or 0.0),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<CustomerOrderItem(id={self.id}, order={self.order_id}, "
            f"menu_item={self.menu_item_id}, qty={self.quantity}, "
            f"unit={self.unit_price}, total={self.total_price})>"
        )
