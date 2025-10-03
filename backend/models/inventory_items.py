from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from db import Base


class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    ean = Column(String(13), unique=True, nullable=True)
    quantity = Column(Integer, default=0)
    unit = Column(String(50), default="unit")  # ex: kg, L, pièces
    supplier_id = Column(Integer, ForeignKey("suppliers.id"))

    # Relation vers Supplier
    supplier = relationship("Supplier", back_populates="supplier_items")
