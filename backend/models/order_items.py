# models/order_items.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from db import Base

class OrderItem(Base):
    __tablename__ = "order_items"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)

    order_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("orders.id"),
        nullable=False,
        index=True,
    )
    menu_item_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("menu_items.id"),
        nullable=False,
        index=True,
    )

    quantity = sa.Column(sa.Float, nullable=False)
    total_price = sa.Column(sa.Float, nullable=False)

    order = relationship("Order", back_populates="items")
    menu_item = relationship("MenuItem", back_populates="order_items")
