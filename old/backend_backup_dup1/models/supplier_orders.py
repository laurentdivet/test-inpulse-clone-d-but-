from sqlalchemy import Column, BigInteger, ForeignKey, Float, DateTime
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class SupplierOrder(Base):
    __tablename__ = "supplier_orders"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    supplier_id = Column(BigInteger, ForeignKey("suppliers.id"), nullable=False)
    total_amount = Column(Float, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relations
    supplier = relationship("Supplier", back_populates="supplier_orders")
