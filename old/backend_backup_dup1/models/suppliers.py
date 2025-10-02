from sqlalchemy import Column, String, BigInteger
from sqlalchemy.orm import relationship
from database import Base

class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=True)

    # Relations
    purchases = relationship("Purchase", back_populates="supplier")
    supplier_orders = relationship("SupplierOrder", back_populates="supplier")  # ✅ inverse ici
