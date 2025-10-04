import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from db import Base


class Ingredient(Base):
    __tablename__ = "ingredients"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    name = sa.Column(sa.String(255), nullable=False, unique=True)
    unit = sa.Column(sa.String(50), server_default="g")
    quantity = sa.Column(sa.Float, server_default="0")
    cost = sa.Column(sa.Float, server_default="0")

    supplier_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id"), nullable=True
    )

    # Relations
    supplier = orm.relationship("Supplier", back_populates="ingredients")
    recipe_ingredients = orm.relationship("RecipeIngredient", back_populates="ingredient")
