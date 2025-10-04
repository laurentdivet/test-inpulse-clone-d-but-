# models/supplier_orders.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from db import Base

SupplierOrderStatus = sa.Enum("pending", "sent", "received", name="supplier_order_status")

class SupplierOrder(Base):
    __tablename__ = "supplier_orders"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)

    supplier_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id"),
        nullable=False,
        index=True,
    )
    order_date = sa.Column(sa.DateTime, server_default=func.current_timestamp())
    total_amount = sa.Column(sa.Float, nullable=False)
    status = sa.Column(SupplierOrderStatus, nullable=False, server_default="pending")
    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())

    supplier = relationship("Supplier", back_populates="supplier_orders")
