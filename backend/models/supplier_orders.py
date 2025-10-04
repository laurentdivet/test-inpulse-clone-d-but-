import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class SupplierOrder(Base):
    __tablename__ = "supplier_orders"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    supplier_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id")
    )
    total_amount = sa.Column(sa.Float, nullable=False)
    status = sa.Column(
        sa.Enum("pending", "sent", "received", name="supplier_order_status"),
        server_default="pending"
    )
    order_date = sa.Column(sa.DateTime, server_default=func.current_timestamp())
    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())

    # Relations
    supplier = orm.relationship("Supplier", back_populates="supplier_orders")
