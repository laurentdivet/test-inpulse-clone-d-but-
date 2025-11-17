#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : Sale (Délice’Go v14.x FULL STABLE)
------------------------------------------------------------
- Compatible pipelines, seeds, calculs de marges et dashboards
- sales_date (avec “s”) exigée par le pipeline
- Méthode compute_from_menu_item robuste
- Aligné SQLAlchemy 2.0 + MySQL InnoDB
============================================================
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text

# Base ORM unique
from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.store import Store
    from backend.models.order import Order
    from backend.models.menu_item import MenuItem


class Sale(Base):
    """
    Table : sales
    Une ligne de vente pour un produit (MenuItem).
    """

    __tablename__ = "sales"
    __module__ = "backend.models.sale"

    __table_args__ = (
        sa.UniqueConstraint(
            "order_id",
            "menu_item_id",
            "sales_date",
            name="uq_sales_order_item_date",
        ),
        sa.Index("ix_sales_store", "store_id"),
        sa.Index("ix_sales_menu_item", "menu_item_id"),
        sa.Index("ix_sales_order", "order_id"),
        sa.Index("ix_sales_date", "sales_date"),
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
        comment="ID unique de la vente",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Point de vente ayant réalisé la vente",
    )

    order_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("orders.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Commande d'origine (si applicable)",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Produit vendu",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer(),
        nullable=False,
        server_default=text("1"),
        comment="Quantité vendue",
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
        comment="Total TTC pour cette ligne de vente",
    )

    total_cost: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Coût de revient total (HT)",
    )

    sales_date: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        index=True,
        server_default=func.current_timestamp(),
        comment="Date / heure de la vente",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="sales",
        lazy="selectin",
    )

    order: Mapped["Order | None"] = relationship(
        "Order",
        back_populates="sales",
        lazy="selectin",
    )

    menu_item: Mapped["MenuItem | None"] = relationship(
        "MenuItem",
        back_populates="sales",
        lazy="selectin",
    )

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> Decimal:
        """Calcule total_price = unit_price × quantity."""
        try:
            total = Decimal(self.unit_price or 0) * Decimal(self.quantity or 0)
            self.total_price = total.quantize(Decimal("0.01"))
        except Exception:
            self.total_price = Decimal("0.00")
        return self.total_price

    def compute_cost(self, cost_unit: Decimal | float | None) -> Decimal:
        """Calcule total_cost = cost_unit × quantity."""
        try:
            cost = Decimal(str(cost_unit or 0)) * Decimal(self.quantity or 0)
            self.total_cost = cost.quantize(Decimal("0.01"))
        except Exception:
            self.total_cost = Decimal("0.00")
        return self.total_cost

    def compute_from_menu_item(self) -> tuple[Decimal, Decimal]:
        """
        Calcule total_price et total_cost depuis le MenuItem :
         - selling_price → unité TTC
         - compute_recipe_cost() ou cost_price → coût unitaire
        """
        # Prix de vente TTC
        if (self.unit_price or 0) == 0:
            if self.menu_item is not None:
                self.unit_price = Decimal(
                    str(getattr(self.menu_item, "selling_price", 0.0))
                ).quantize(Decimal("0.01"))

        # Coût unitaire (recette > fallback)
        try:
            cost_unit = Decimal(str(self.menu_item.compute_recipe_cost()))
        except Exception:
            cost_unit = Decimal(str(getattr(self.menu_item, "cost_price", "0.00")))

        return self.compute_total(), self.compute_cost(cost_unit)

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None) if self.store else None,
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None)
            if self.menu_item else None,
            "quantity": int(self.quantity or 0),
            "unit_price": float(self.unit_price or 0),
            "total_price": float(self.total_price or 0),
            "total_cost": float(self.total_cost or 0),
            "sales_date": self.sales_date.isoformat() if self.sales_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # Représentation
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<Sale(id={self.id}, store={self.store_id}, order={self.order_id}, "
            f"menu_item={self.menu_item_id}, qty={self.quantity}, "
            f"unit={self.unit_price}, total={self.total_price}, cost={self.total_cost})>"
        )
