#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🍳 Modèle : RecipeIngredient (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Table de liaison entre Recipe et Ingredient.
Indique la quantité, l’unité, le taux de perte (%) et le coût total
de chaque ingrédient utilisé dans une recette.

Relations :
 - Recipe → recipe_ingredients
 - Ingredient → recipe_ingredients
============================================================
"""

from __future__ import annotations
from decimal import Decimal
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from backend.db import Base


class RecipeIngredient(Base):
    """
    Table : recipe_ingredients
    --------------------------
    Lie une recette (Recipe) à un ingrédient (Ingredient)
    avec sa quantité, son unité et son taux de perte.
    """

    __tablename__ = "recipe_ingredients"
    __module__ = "backend.models.recipe_ingredient"

    __table_args__ = (
        sa.UniqueConstraint("recipe_id", "ingredient_id", name="uq_recipe_ingredient_unique"),
        sa.Index("ix_recipeingredient_recipe_id", "recipe_id"),
        sa.Index("ix_recipeingredient_ingredient_id", "ingredient_id"),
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
        comment="Identifiant unique de la ligne ingrédient-recette",
    )

    recipe_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("recipes.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Référence vers la recette associée",
    )

    ingredient_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("ingredients.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Référence vers l’ingrédient utilisé",
    )

    quantity: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité utilisée de cet ingrédient dans la recette",
    )

    unit: Mapped[str] = mapped_column(
        sa.String(20),
        nullable=False,
        server_default=text("'g'"),
        comment="Unité de mesure (ex: g, L, pièce)",
    )

    waste_rate: Mapped[Decimal] = mapped_column(
        sa.Numeric(5, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Taux de perte (%) appliqué au coût total de l’ingrédient",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la ligne recette-ingrédient",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de la ligne recette-ingrédient",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    recipe: Mapped["Recipe"] = relationship(
        "Recipe",
        back_populates="recipe_ingredients",
        lazy="selectin",
        passive_deletes=True,
        doc="Recette à laquelle appartient cet ingrédient.",
    )

    ingredient: Mapped["Ingredient"] = relationship(
        "Ingredient",
        back_populates="recipe_ingredients",
        lazy="selectin",
        passive_deletes=True,
        doc="Ingrédient utilisé dans la recette.",
    )

    # ============================================================
    # ✅ Validations
    # ============================================================

    @validates("quantity")
    def _validate_quantity(self, key: str, value) -> Decimal:
        if value is None:
            return Decimal("0.000")
        if isinstance(value, (int, float)):
            value = Decimal(str(value))
        return max(value, Decimal("0.000")).quantize(Decimal("0.001"))

    @validates("waste_rate")
    def _validate_waste_rate(self, key: str, value) -> Decimal:
        if value is None:
            return Decimal("0.00")
        if isinstance(value, (int, float)):
            value = Decimal(str(value))
        return max(value, Decimal("0.00")).quantize(Decimal("0.01"))

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def total_cost(self) -> Decimal:
        """
        Calcule le coût total de cet ingrédient dans la recette :
        (coût unitaire × quantité) × (1 + taux de perte / 100).
        Retourne 0.00 si données manquantes.
        """
        try:
            unit_cost = Decimal(
                getattr(self.ingredient, "cost_price", None)
                or getattr(self.ingredient, "cost", 0)
                or 0
            )
            qty = self.quantity or Decimal("0.000")
            waste_factor = Decimal("1.00") + ((self.waste_rate or Decimal("0.00")) / Decimal("100.00"))
            total = (unit_cost * qty * waste_factor).quantize(Decimal("0.01"))
            return total
        except Exception as e:
            print(
                f"[WARN] Erreur calcul coût ingrédient "
                f"(recipe_id={self.recipe_id}, ingredient_id={self.ingredient_id}): {e}"
            )
            return Decimal("0.00")

    def formatted_cost(self) -> str:
        """Retourne une version lisible du coût total (ex: '1.25 €')."""
        return f"{self.total_cost():.2f} €"

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une version sérialisable pour API ou dashboard."""
        return {
            "id": self.id,
            "recipe_id": self.recipe_id,
            "ingredient_id": self.ingredient_id,
            "ingredient_name": getattr(self.ingredient, "name", None),
            "ingredient_category": getattr(self.ingredient, "category", None),
            "ingredient_cost": float(
                getattr(self.ingredient, "cost_price", None)
                or getattr(self.ingredient, "cost", 0.0)
            ),
            "quantity": float(self.quantity or 0.0),
            "unit": self.unit,
            "waste_rate": float(self.waste_rate or 0.0),
            "total_cost": float(self.total_cost() or 0.0),
            "formatted_cost": self.formatted_cost(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<RecipeIngredient(id={self.id}, recipe_id={self.recipe_id}, "
            f"ingredient_id={self.ingredient_id}, qty={self.quantity}, "
            f"unit='{self.unit}', waste_rate={self.waste_rate})>"
        )
