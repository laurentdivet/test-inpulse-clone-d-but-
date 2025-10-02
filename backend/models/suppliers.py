from sqlalchemy import Column, BigInteger, String
from sqlalchemy.orm import relationship
from db import Base

class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=True)

    # Relations
    purchases = relationship("Purchase", back_populates="supplier")
    supplier_orders = relationship("SupplierOrder", back_populates="supplier")
    supplier_items = relationship("SupplierItem", back_populates="supplier")  # ✅ ajout
