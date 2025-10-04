import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from db import Base


class MenuItem(Base):
    __tablename__ = "menu_items"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    name = sa.Column(sa.String(255), nullable=False, unique=True)
    category = sa.Column(sa.String(100))
    selling_price = sa.Column(sa.Float, nullable=False)

    recipe_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("recipes.id"), nullable=True
    )

    # Relations
    recipe = orm.relationship("Recipe", back_populates="menu_items")
    order_items = orm.relationship("OrderItem", back_populates="menu_item")
    forecasts = orm.relationship("SalesForecast", back_populates="menu_item")
