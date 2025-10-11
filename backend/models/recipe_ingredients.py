#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : RecipeIngredient (harmonisé DB)
------------------------------------------------------------
Table de liaison entre Recipe et Ingredient.
Indique la quantité de chaque ingrédient utilisée dans une recette,
et son coût réel tenant compte du taux de perte (%).
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class RecipeIngredient(Base):
    """
    Table : recipe_ingredients
    --------------------------
    Lie une recette (Recipe) à un ingrédient (Ingredient)
    avec sa quantité, son unité et son taux de perte.
    """

    __tablename__ = "recipe_ingredients"
    __table_args__ = (
        sa.UniqueConstraint("recipe_id", "ingredient_id", name="uq_recipe_ingredient_unique"),
        sa.Index("ix_recipeingredient_recipe_id", "recipe_id"),
        sa.Index("ix_recipeingredient_ingredient_id", "ingredient_id"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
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
        index=True,
        comment="Référence à la recette associée",
    )

    ingredient_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("ingredients.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Référence à l’ingrédient associé",
    )

    quantity: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Quantité utilisée de cet ingrédient dans la recette",
    )

    unit: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'g'"),
        comment="Unité de mesure utilisée (ex : g, L, pièce)",
    )

    waste_rate: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Taux de perte (%) appliqué au coût total de l’ingrédient",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la ligne recette-ingrédient",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière modification de la ligne",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    recipe: Mapped["Recipe"] = relationship(
        "Recipe",
        back_populates="recipe_ingredients",
        lazy="joined",
        doc="Recette associée à cet ingrédient.",
    )

    ingredient: Mapped["Ingredient"] = relationship(
        "Ingredient",
        back_populates="recipe_ingredients",
        lazy="joined",
        doc="Ingrédient utilisé dans la recette.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def total_cost(self) -> float:
        """
        Calcule le coût total de cet ingrédient dans la recette :
        (coût unitaire × quantité) × (1 + taux de perte / 100)
        Retourne 0.0 si les données sont incomplètes ou invalides.
        """
        try:
            cost_unit = float(getattr(self.ingredient, "cost", 0.0) or 0.0)
            qty = float(self.quantity or 0.0)
            waste_factor = 1 + (float(self.waste_rate or 0.0) / 100.0)
            total = cost_unit * qty * waste_factor
            return round(total, 2)
        except Exception as e:
            print(
                f"[WARN] Erreur de calcul coût ingrédient "
                f"(recipe_id={self.recipe_id}, ingredient_id={self.ingredient_id}): {e}"
            )
            return 0.0

    def formatted_cost(self) -> str:
        """Retourne une version lisible du coût total (ex : '1.25 €')."""
        return f"{self.total_cost():.2f} €"

    def as_dict(self) -> dict:
        """Retourne une représentation lisible pour API / dashboard / export."""
        return {
            "id": self.id,
            "recipe_id": self.recipe_id,
            "ingredient_id": self.ingredient_id,
            "ingredient_name": getattr(self.ingredient, "name", None),
            "ingredient_category": getattr(self.ingredient, "category", None),
            "ingredient_cost": getattr(self.ingredient, "cost", 0.0),
            "quantity": self.quantity,
            "unit": self.unit,
            "waste_rate": self.waste_rate,
            "total_cost": self.total_cost(),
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
