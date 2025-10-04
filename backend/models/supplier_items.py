import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from db import Base


class SupplierItem(Base):
    __tablename__ = "supplier_items"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    supplier_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id")
    )
    inventory_item_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("inventory_items.id")
    )
    price = sa.Column(sa.Float, nullable=False)

    # Relations
    supplier = orm.relationship("Supplier", back_populates="supplier_items")
    inventory_item = orm.relationship("InventoryItem", back_populates="supplier_items")
