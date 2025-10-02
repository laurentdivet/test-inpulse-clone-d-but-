from sqlalchemy import Column, Integer, Float, DateTime, String
from db import Base

class Sale(Base):
    __tablename__ = "sales"
    id = Column(Integer, primary_key=True, index=True)
    menu_item = Column(String(255), nullable=False)
    quantity = Column(Integer, nullable=False)
    total = Column(Float, nullable=False)
    order_date = Column(DateTime, nullable=False)
