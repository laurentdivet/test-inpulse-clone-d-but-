import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from db import Base


class OrderItem(Base):
    __tablename__ = "order_items"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    order_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("orders.id")
    )
    menu_item_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("menu_items.id")
    )
    quantity = sa.Column(sa.Integer, nullable=False)
    total_price = sa.Column(sa.Float, nullable=False)

    # Relations
    order = orm.relationship("Order", back_populates="order_items")
    menu_item = orm.relationship("MenuItem", back_populates="order_items")
