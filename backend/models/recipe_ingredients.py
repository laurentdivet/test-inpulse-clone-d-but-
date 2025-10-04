"""
Modèle : RecipeIngredient
Table de liaison entre Recipe et Ingredient.
Indique la quantité de chaque ingrédient utilisée dans une recette.
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from db import Base


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"

    # === Colonnes ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    recipe_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("recipes.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )

    ingredient_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("ingredients.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )

    quantity = sa.Column(sa.Float, nullable=False, server_default="0")
    unit = sa.Column(sa.String(50), nullable=True, server_default="g")
    waste_rate = sa.Column(sa.Float, nullable=True, server_default="0")  # Pourcentage de perte

    # === Relations ===
    recipe = orm.relationship("Recipe", back_populates="recipe_ingredients", lazy="joined")
    ingredient = orm.relationship("Ingredient", back_populates="recipe_ingredients", lazy="joined")

    # === Méthodes utilitaires ===
    def total_cost(self):
        """Retourne le coût total de cet ingrédient pour la recette."""
        if not self.ingredient:
            return 0.0
        base_cost = (self.ingredient.cost or 0.0) * (self.quantity or 0.0)
        if self.waste_rate:
            base_cost *= (1 + (self.waste_rate / 100.0))
        return round(base_cost, 2)

    def __repr__(self):
        return (
            f"<RecipeIngredient("
            f"recipe_id={self.recipe_id}, ingredient_id={self.ingredient_id}, "
            f"quantity={self.quantity}, unit='{self.unit}', waste_rate={self.waste_rate})>"
        )
