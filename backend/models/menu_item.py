#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modèle : MenuItem (Délice’Go v14.x FINAL — ORM Stable)
Produit vendable, intégré au pipeline prévisions + production + e-commerce.
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from decimal import Decimal
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Base ORM du projet
from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.recipe import Recipe
    from backend.models.supplier import Supplier
    from backend.models.order_item import OrderItem
    from backend.models.customer_order_item import CustomerOrderItem
    from backend.models.sale import Sale
    from backend.models.sales_forecast import SalesForecast
    from backend.models.forecast_detail import ForecastDetail
    from backend.models.production_batch import ProductionBatch
    from backend.models.bom import BOM


class MenuItem(Base):
    """Produit vendable (plats, desserts, boissons, menus...)."""

    __tablename__ = "menu_items"
    __module__ = "backend.models.menu_item"

    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_menuitem_name"),
        sa.UniqueConstraint("ean", name="uq_menuitem_ean"),
        sa.Index("ix_menuitem_name", "name"),
        sa.Index("ix_menuitem_category", "category"),
        sa.Index("ix_menuitem_is_active", "is_active"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # =============================================================
    # Colonnes principales
    # =============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        comment="Nom commercial du produit",
    )

    ean: Mapped[str | None] = mapped_column(
        sa.String(13, collation="utf8mb4_unicode_ci"),
        nullable=True,
        unique=True,
        comment="Code-barres EAN13",
    )

    category: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Catégorie : Italien, Asiatique, Salade, Dessert...",
    )

    selling_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Prix TTC de vente",
    )

    cost_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Coût de revient fallback (si pas de recette)",
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="Produit actif ou non",
    )

    # =============================================================
    # Clés étrangères
    # =============================================================

    recipe_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("recipes.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
    )

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
    )

    # =============================================================
    # Métadonnées
    # =============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    )

    # =============================================================
    # Relations ORM
    # =============================================================

    recipe: Mapped["Recipe | None"] = relationship(
        "Recipe",
        back_populates="menu_item",
        lazy="selectin",
        uselist=False,
    )

    supplier: Mapped["Supplier | None"] = relationship(
        "Supplier",
        back_populates="menu_items",
        lazy="selectin",
    )

    order_items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="menu_item",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    customer_order_items: Mapped[list["CustomerOrderItem"]] = relationship(
        "CustomerOrderItem",
        back_populates="menu_item",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    sales: Mapped[list["Sale"]] = relationship(
        "Sale",
        back_populates="menu_item",
        lazy="selectin",
        cascade="save-update, merge",
    )

    forecasts: Mapped[list["SalesForecast"]] = relationship(
        "SalesForecast",
        back_populates="menu_item",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="menu_item",
        lazy="selectin",
        cascade="save-update, merge",
        passive_deletes=True,
    )

    production_batches: Mapped[list["ProductionBatch"]] = relationship(
        "ProductionBatch",
        back_populates="menu_item",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    boms: Mapped[list["BOM"]] = relationship(
        "BOM",
        back_populates="menu_item",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    # =============================================================
    # Méthodes utilitaires
    # =============================================================

    def compute_recipe_cost(self) -> float:
        """Coût total basé sur la recette si présente."""
        try:
            if not self.recipe or not getattr(self.recipe, "recipe_ingredients", None):
                return float(self.cost_price or 0.0)

            total = sum(
                ri.total_cost()
                for ri in self.recipe.recipe_ingredients
                if hasattr(ri, "total_cost")
            )
            return round(float(total or 0.0), 2)

        except Exception:
            return float(self.cost_price or 0.0)

    def gross_margin(self) -> float:
        cost = self.compute_recipe_cost()
        return round(float(self.selling_price or 0.0) - cost, 2)

    def gross_margin_rate(self) -> float:
        price = float(self.selling_price or 0.0)
        if price <= 0:
            return 0.0
        return round((self.gross_margin() / price) * 100, 2)

    # =============================================================
    # Sérialisation
    # =============================================================

    def as_dict(self) -> dict:
        cost = self.compute_recipe_cost()
        margin = round(float(self.selling_price or 0.0) - cost, 2)

        return {
            "id": self.id,
            "name": self.name,
            "ean": self.ean,
            "category": self.category,
            "selling_price": float(self.selling_price or 0.0),
            "cost_price": float(cost),
            "gross_margin": margin,
            "gross_margin_rate": self.gross_margin_rate(),
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None),
            "recipe_id": self.recipe_id,
            "recipe_name": getattr(self.recipe, "name", None),
            "is_active": bool(self.is_active),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # =============================================================
    # Représentation
    # =============================================================

    def __repr__(self) -> str:
        return (
            f"<MenuItem(id={self.id}, name='{self.name}', price={self.selling_price}, "
            f"margin={self.gross_margin()} €, rate={self.gross_margin_rate()}%, "
            f"active={self.is_active})>"
        )
