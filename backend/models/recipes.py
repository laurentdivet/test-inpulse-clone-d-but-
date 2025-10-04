"""
Modèle : Recipe
Représente une recette associée à un produit vendable (MenuItem).
Chaque recette est composée de plusieurs RecipeIngredient (ingrédients + quantités).
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class Recipe(Base):
    __tablename__ = "recipes"

    # === Colonnes ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    name = sa.Column(sa.String(255), nullable=False, unique=True, index=True)
    description = sa.Column(sa.Text, nullable=True)

    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())
    updated_at = sa.Column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )

    # === Relations ===

    # 🔗 Lien 1–1 avec MenuItem
    menu_item = orm.relationship(
        "MenuItem",
        back_populates="recipe",
        uselist=False,
        lazy="joined",
        cascade="all, delete-orphan"
    )

    # 🔗 Lien 1–N avec RecipeIngredient
    recipe_ingredients = orm.relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        lazy="joined",
    )

    # === Méthodes utilitaires ===

    def total_cost(self):
        """Calcule le coût total de la recette (coût ingrédient × quantité)."""
        total = 0.0
        if self.recipe_ingredients:
            for ri in self.recipe_ingredients:
                if ri.ingredient:
                    base_cost = (ri.ingredient.cost or 0.0) * (ri.quantity or 0.0)
                    if getattr(ri, "waste_rate", None):
                        base_cost *= (1 + (ri.waste_rate / 100.0))
                    total += base_cost
        return round(total, 2)

    def __repr__(self):
        return (
            f"<Recipe(id={self.id}, name='{self.name}', "
            f"ingredients={len(self.recipe_ingredients or [])})>"
        )
