from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from db import Base


class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True)
    ean = Column(String(13), unique=True, nullable=True) 
    unit = Column(String(50), nullable=False)   # ex: kg, pièce
    unit_price = Column(Float, nullable=False)

    # Relations
    supplier_items = relationship("SupplierItem", back_populates="inventory_item", cascade="all, delete-orphan")
