#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : OrderItem (Délice’Go v14.x — SQLAlchemy 2.0 STABLE)
------------------------------------------------------------
Ligne d’une commande interne :
 - liée à Order (obligatoire)
 - liée à MenuItem (optionnelle)
 - calcule automatiquement son total TTC
============================================================
"""

from __future__ import annotations

from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

# Base ORM unique
from backend.core.database import Base


class OrderItem(Base):
    """
    Table : order_items
    -------------------
    Lignes d’une commande interne.
    """

    __tablename__ = "order_items"
    __module__ = "backend.models.order_item"

    __table_args__ = (
        sa.UniqueConstraint("order_id", "menu_item_id",
                            name="uq_orderitem_unique_pair"),
        sa.Index("ix_orderitem_order_id", "order_id"),
        sa.Index("ix_orderitem_menu_item_id", "menu_item_id"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # Colonnes
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique",
    )

    order_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "orders.id",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="Commande parente",
    )

    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "menu_items.id",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Produit associé",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer(),
        nullable=False,
        server_default=text("1"),
        comment="Quantité",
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
        comment="Total TTC (€)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour",
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="order_items",
        lazy="selectin",
    )

    menu_item: Mapped["MenuItem | None"] = relationship(
        "MenuItem",
        back_populates="order_items",
        lazy="selectin",
    )

    # ============================================================
    # Validations
    # ============================================================

    @validates("unit_price")
    @validates("total_price")
    def _validate_decimal(self, key, value):
        """Force 2 décimales propres."""
        if value is None:
            return Decimal("0.00")
        if not isinstance(value, Decimal):
            value = Decimal(str(value))
        return value.quantize(Decimal("0.01"))

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> Decimal:
        """
        total_price = quantity × unit_price
        """

        try:
            q = Decimal(str(self.quantity or 0))
            p = Decimal(str(self.unit_price or 0))
            self.total_price = (q * p).quantize(Decimal("0.01"))
        except Exception:
            self.total_price = Decimal("0.00")

        return self.total_price

    # ============================================================
    # JSON
    # ============================================================

    def as_dict(self) -> dict:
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
    # Représentation
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<OrderItem(id={self.id}, order_id={self.order_id}, "
            f"menu_item_id={self.menu_item_id}, qty={self.quantity}, "
            f"unit_price={self.unit_price}, total={self.total_price})>"
        )
