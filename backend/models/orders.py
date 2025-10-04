import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class Order(Base):
    __tablename__ = "orders"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    customer_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("customers.id")
    )
    total_amount = sa.Column(sa.Float, nullable=False)
    status = sa.Column(
        sa.Enum("pending", "completed", "cancelled", name="order_status"),
        server_default="pending"
    )
    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())

    # Relations
    customer = orm.relationship("Customer", back_populates="orders")
    order_items = orm.relationship("OrderItem", back_populates="order")
    sales = orm.relationship("Sale", back_populates="order")
