#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🍳 Modèle : RecipeIngredient (Délice’Go v14.x — SQLAlchemy 2.0 STABLE)
------------------------------------------------------------
Liaison entre Recipe et Ingredient.

Gère :
 - quantité utilisée
 - unité (g, ml, pièce…)
 - taux de perte (%)
 - coût total calculé (avec waste_rate)
============================================================
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy.sql import func, text

# Base ORM unique
from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.recipe import Recipe
    from backend.models.ingredient import Ingredient


class RecipeIngredient(Base):
    """
    Table : recipe_ingredients
    Liaison recette ↔ ingrédient avec quantité, unité, perte et coût.
    """

    __tablename__ = "recipe_ingredients"
    __module__ = "backend.models.recipe_ingredient"

    __table_args__ = (
        sa.UniqueConstraint("recipe_id", "ingredient_id", name="uq_recipe_ingredient"),
        sa.Index("ix_recipeingredient_recipe_id", "recipe_id"),
        sa.Index("ix_recipeingredient_ingredient_id", "ingredient_id"),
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
        comment="ID unique du lien recette ↔ ingrédient",
    )

    recipe_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("recipes.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="ID de la recette",
    )

    ingredient_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("ingredients.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="ID de l'ingrédient",
    )

    quantity: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité utilisée dans la recette",
    )

    unit: Mapped[str] = mapped_column(
        sa.String(20, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'g'"),
        comment="Unité de mesure (g, ml, pièce, etc.)",
    )

    waste_rate: Mapped[Decimal] = mapped_column(
        sa.Numeric(5, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Taux de perte (%) appliqué à cette matière",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    recipe: Mapped["Recipe"] = relationship(
        "Recipe",
        back_populates="recipe_ingredients",
        lazy="selectin",
    )

    ingredient: Mapped["Ingredient"] = relationship(
        "Ingredient",
        back_populates="recipe_ingredients",
        lazy="selectin",
    )

    # ============================================================
    # Validations
    # ============================================================

    @validates("quantity")
    def _validate_quantity(self, key: str, value) -> Decimal:
        if value is None:
            return Decimal("0.000")
        if not isinstance(value, Decimal):
            value = Decimal(str(value))
        return max(value, Decimal("0.000")).quantize(Decimal("0.001"))

    @validates("waste_rate")
    def _validate_waste_rate(self, key: str, value) -> Decimal:
        if value is None:
            return Decimal("0.00")
        if not isinstance(value, Decimal):
            value = Decimal(str(value))
        return max(value, Decimal("0.00")).quantize(Decimal("0.01"))

    # ============================================================
    # Calculs utilitaires
    # ============================================================

    def total_cost(self) -> Decimal:
        """
        Coût total = (coût_ingrédient × quantité) × (1 + waste_rate/100)

        Ingredient.cost est la valeur correcte
        (Ingredient n’a PAS de cost_price).
        """
        try:
            unit_cost = Decimal(str(getattr(self.ingredient, "cost", 0) or 0))

            qty = self.quantity or Decimal("0.000")
            waste_multiplier = Decimal("1.00") + (
                (self.waste_rate or Decimal("0.00")) / Decimal("100.00")
            )

            total = unit_cost * qty * waste_multiplier
            return total.quantize(Decimal("0.01"))

        except Exception:
            return Decimal("0.00")

    def formatted_cost(self) -> str:
        return f"{self.total_cost():.2f} €"

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        unit_cost = float(getattr(self.ingredient, "cost", 0.0) or 0.0)

        return {
            "id": self.id,
            "recipe_id": self.recipe_id,
            "ingredient_id": self.ingredient_id,
            "ingredient_name": getattr(self.ingredient, "name", None),
            "ingredient_cost": unit_cost,
            "quantity": float(self.quantity),
            "unit": self.unit,
            "waste_rate": float(self.waste_rate),
            "total_cost": float(self.total_cost()),
            "formatted_cost": self.formatted_cost(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<RecipeIngredient(id={self.id}, recipe={self.recipe_id}, "
            f"ingredient={self.ingredient_id}, qty={self.quantity}, "
            f"unit='{self.unit}', waste={self.waste_rate}%)>"
        )
