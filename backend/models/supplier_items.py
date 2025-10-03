from sqlalchemy import Column, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship
from db import Base


class SupplierItem(Base):
    __tablename__ = "supplier_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    inventory_item_id = Column(Integer, ForeignKey("inventory_items.id"), nullable=False)
    price = Column(Float, nullable=False)

    # Relations
    supplier = relationship("Supplier", back_populates="supplier_items")
    inventory_item = relationship("InventoryItem", back_populates="supplier_items")
