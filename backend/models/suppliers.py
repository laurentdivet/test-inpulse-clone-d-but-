from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from db import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    email = Column(String(255))
    phone = Column(String(50))

    purchases = relationship("Purchase", back_populates="supplier", cascade="all, delete-orphan")
    supplier_orders = relationship("SupplierOrder", back_populates="supplier", cascade="all, delete-orphan")

    # ✅ Correction : relation vers SupplierItem (et non InventoryItem direct)
    supplier_items = relationship("SupplierItem", back_populates="supplier", cascade="all, delete-orphan")

    ingredients = relationship("Ingredient", back_populates="supplier", cascade="all, delete-orphan")
