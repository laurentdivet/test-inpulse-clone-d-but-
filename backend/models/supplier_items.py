# models/supplier_items.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from db import Base

class SupplierItem(Base):
    __tablename__ = "supplier_items"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)

    supplier_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id"),
        nullable=False,
    )
    inventory_item_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("inventory_items.id"),
        nullable=False,
    )
    price = sa.Column(sa.Float, nullable=False)

    supplier = relationship("Supplier", back_populates="supplier_items")
    inventory_item = relationship("InventoryItem", back_populates="supplier_items")
