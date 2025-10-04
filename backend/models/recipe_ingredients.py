import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from db import Base


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    recipe_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("recipes.id")
    )
    ingredient_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("ingredients.id")
    )
    quantity = sa.Column(sa.Float, nullable=False)

    # Relations
    recipe = orm.relationship("Recipe", back_populates="recipe_ingredients")
    ingredient = orm.relationship("Ingredient", back_populates="recipe_ingredients")
