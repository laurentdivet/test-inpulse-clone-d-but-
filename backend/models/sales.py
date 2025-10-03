from sqlalchemy import Column, Integer, ForeignKey, DateTime, Float
from db import Base

class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    sale_date = Column(DateTime, nullable=False)
    revenue = Column(Float, nullable=False)
