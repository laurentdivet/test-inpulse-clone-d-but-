from sqlalchemy import Column, BigInteger, ForeignKey, Float
from sqlalchemy.orm import relationship
from db import Base

class SupplierItem(Base):
    __tablename__ = "supplier_items"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    supplier_id = Column(BigInteger, ForeignKey("suppliers.id"), nullable=False)
    inventory_item_id = Column(BigInteger, ForeignKey("inventory_items.id"), nullable=False)
    unit_price = Column(Float, nullable=False)  # Prix fournisseur pour cet ingrédient

    # Relations
    supplier = relationship("Supplier", back_populates="supplier_items")
    inventory_item = relationship("InventoryItem", back_populates="supplier_items")
