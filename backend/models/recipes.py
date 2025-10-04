# models/recipes.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from db import Base

class Recipe(Base):
    __tablename__ = "recipes"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    name = sa.Column(sa.String(255), nullable=False, unique=True)

    recipe_ingredients = relationship("RecipeIngredient", back_populates="recipe")
    menu_items = relationship("MenuItem", back_populates="recipe")
