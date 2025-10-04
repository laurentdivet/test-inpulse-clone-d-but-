# models/menu_item.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from db import Base

class MenuItem(Base):
    __tablename__ = "menu_items"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    name = sa.Column(sa.String(255), nullable=False, unique=True)
    category = sa.Column(sa.String(100))
    selling_price = sa.Column(sa.Float, nullable=False)

    recipe_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("recipes.id"),
        nullable=True,
    )

    recipe = relationship("Recipe", back_populates="menu_items")
    order_items = relationship("OrderItem", back_populates="menu_item")
    forecasts = relationship("SalesForecast", back_populates="menu_item")
