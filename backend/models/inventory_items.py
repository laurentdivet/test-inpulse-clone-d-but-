# models/inventory_items.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from db import Base

class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    name = sa.Column(sa.String(255), nullable=False, index=True)
    ean = sa.Column(sa.String(20), index=True)
    unit = sa.Column(sa.String(20), nullable=False)
    unit_price = sa.Column(sa.Float, nullable=False)

    supplier_items = relationship("SupplierItem", back_populates="inventory_item")
