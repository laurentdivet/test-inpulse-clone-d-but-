import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from db import Base


class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    name = sa.Column(sa.String(255), nullable=False)
    ean = sa.Column(sa.String(50), unique=True)
    unit = sa.Column(sa.String(50))
    unit_price = sa.Column(sa.Float)

    # Relations
    supplier_items = orm.relationship("SupplierItem", back_populates="inventory_item")
