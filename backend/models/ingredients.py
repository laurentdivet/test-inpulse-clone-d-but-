# models/ingredients.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from db import Base

class Ingredient(Base):
    __tablename__ = "ingredients"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    name = sa.Column(sa.String(255), nullable=False, unique=True)
    unit = sa.Column(sa.String(50), nullable=False, server_default="g")
    quantity = sa.Column(sa.Float, nullable=False, server_default="0")
    cost = sa.Column(sa.Float, nullable=False, server_default="0")

    supplier_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id"),
        index=True,
        nullable=True,
    )

    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())

    supplier = relationship("Supplier", back_populates="ingredients")
    recipe_ingredients = relationship("RecipeIngredient", back_populates="ingredient")
