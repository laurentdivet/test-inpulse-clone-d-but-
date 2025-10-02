from sqlalchemy import Column, Integer, String, Float, ForeignKey
from backend.db.database import Base

class SupplierItem(Base):
    __tablename__ = "supplier_items"

    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    name = Column(String(255), nullable=False)
    unit_price = Column(Float, nullable=False)
