# models/recipe_ingredients.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from db import Base

class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)

    recipe_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("recipes.id"),
        nullable=False,
    )
    ingredient_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("ingredients.id"),
        nullable=False,
    )
    quantity = sa.Column(sa.Float, nullable=False)

    recipe = relationship("Recipe", back_populates="recipe_ingredients")
    ingredient = relationship("Ingredient", back_populates="recipe_ingredients")
