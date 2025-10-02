from sqlalchemy import Column, Integer, String, Float
from db import Base

class Inventory(Base):
    __tablename__ = "inventory"
    id = Column(Integer, primary_key=True, index=True)
    item_name = Column(String(255), nullable=False)
    stock_qty = Column(Float, default=0)
