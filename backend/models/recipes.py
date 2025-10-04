import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from db import Base


class Recipe(Base):
    __tablename__ = "recipes"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    name = sa.Column(sa.String(255), nullable=False, unique=True)

    # Relations
    menu_items = orm.relationship("MenuItem", back_populates="recipe")
    recipe_ingredients = orm.relationship("RecipeIngredient", back_populates="recipe")
