# models/orders.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from db import Base

OrderStatus = sa.Enum("pending", "completed", "cancelled", name="order_status")

class Order(Base):
    __tablename__ = "orders"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    customer_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("customers.id"),
        index=True,
        nullable=True,
    )
    total_amount = sa.Column(sa.Float, nullable=False)
    status = sa.Column(OrderStatus, nullable=False, server_default="pending")
    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())

    customer = relationship("Customer", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")
    sales = relationship("Sale", back_populates="order")
