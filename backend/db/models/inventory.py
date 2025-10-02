from sqlalchemy import Column, Integer, String, Float
from backend.db.database import Base

class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    quantity = Column(Float, default=0.0)
    unit = Column(String(50))
