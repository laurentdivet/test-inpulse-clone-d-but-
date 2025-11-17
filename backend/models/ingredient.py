#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modèle : Ingredient (Délice’Go v14.x FINAL)
------------------------------------------
Ingrédient utilisé dans :
 - RecipeIngredient
 - BOMItem
 - InventoryItem
 - Achats fournisseurs

Compatible SQLAlchemy 2.0 / MySQL 8 UTF8MB4.
"""

from __future__ import annotations
from decimal import Decimal
from typing import TYPE_CHECKING
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy.sql import func, text

from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.supplier import Supplier
    from backend.models.inventory_item import InventoryItem
    from backend.models.recipe_ingredient import RecipeIngredient
    from backend.models.bom_item import BOMItem


class Ingredient(Base):
    """
    Table : ingredients
    Ingrédient de base utilisé dans recettes, BOM et inventaire.
    """

    __tablename__ = "ingredients"
    __module__ = "backend.models.ingredient"

    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_ingredient_name"),
        sa.Index("ix_ingredient_name", "name"),
        sa.Index("ix_ingredient_category", "category"),
        sa.Index("ix_ingredient_supplier_id", "supplier_id"),
        sa.Index("ix_ingredient_inventory_item_id", "inventory_item_id"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ========================================================================
    # Colonnes principales
    # ========================================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="ID unique de l’ingrédient",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        comment="Nom de l’ingrédient (ex : Saumon, Tomate, Riz...)",
    )

    category: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        server_default=text("'Autre'"),
        comment="Catégorie (Poisson, Légume, Sauce...)",
    )

    unit: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'g'"),
        comment="Unité principale (g, kg, ml, pièce...)",
    )

    quantity: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité disponible",
    )

    cost: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Coût unitaire (€ / unité)",
    )

    allergen: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Allergène éventuel",
    )

    # ========================================================================
    # Clés étrangères
    # ========================================================================

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Fournisseur principal",
    )

    inventory_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("inventory_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Lien éventuel vers un article d’inventaire",
    )

    # ========================================================================
    # Horodatage
    # ========================================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text(
            "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"
        ),
    )

    # ========================================================================
    # Relations ORM
    # ========================================================================

    supplier: Mapped["Supplier | None"] = relationship(
        "Supplier",
        back_populates="ingredients",
        lazy="selectin",
    )

    inventory_item: Mapped["InventoryItem | None"] = relationship(
        "InventoryItem",
        lazy="selectin",
    )

    recipe_ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        "RecipeIngredient",
        back_populates="ingredient",
        cascade="all, delete-orphan",
        lazy="selectin",
        passive_deletes=True,
    )

    bom_items: Mapped[list["BOMItem"]] = relationship(
        "BOMItem",
        back_populates="ingredient",
        cascade="all, delete-orphan",
        lazy="selectin",
        passive_deletes=True,
    )

    # ========================================================================
    # Validations
    # ========================================================================

    @validates("quantity")
    def _validate_quantity(self, key, value):
        if value is None:
            return Decimal("0.000")
        value = Decimal(str(value))
        return max(value, Decimal("0.000")).quantize(Decimal("0.001"))

    @validates("cost")
    def _validate_cost(self, key, value):
        if value is None:
            return Decimal("0.000")
        value = Decimal(str(value))
        return value.quantize(Decimal("0.001"))

    # ========================================================================
    # Méthodes utilitaires
    # ========================================================================

    def total_value(self) -> float:
        """Valeur totale = quantité × coût unitaire."""
        try:
            return float((Decimal(self.quantity) * Decimal(self.cost)).quantize(Decimal("0.01")))
        except Exception:
            return 0.0

    def formatted_cost(self) -> str:
        try:
            return f"{float(self.cost):.3f} €/{self.unit}"
        except Exception:
            return f"0.000 €/{self.unit}"

    # ========================================================================
    # Sérialisation
    # ========================================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "unit": self.unit,
            "quantity": float(self.quantity or 0),
            "cost": float(self.cost or 0),
            "formatted_cost": self.formatted_cost(),
            "allergen": self.allergen,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None)
            if self.supplier else None,
            "inventory_item_id": self.inventory_item_id,
            "inventory_item_name": getattr(self.inventory_item, "name", None)
            if self.inventory_item else None,
            "total_value": self.total_value(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    # ========================================================================
    # Représentation
    # ========================================================================

    def __repr__(self) -> str:
        return (
            f"<Ingredient(id={self.id}, name='{self.name}', cat='{self.category}', "
            f"unit='{self.unit}', qty={self.quantity}, cost={self.cost}, "
            f"supplier={self.supplier_id}, inventory_item={self.inventory_item_id})>"
        )
