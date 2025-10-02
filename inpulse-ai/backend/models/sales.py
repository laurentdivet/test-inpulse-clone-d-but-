from sqlalchemy import Column, Integer, String, DateTime, Float
from models.base import Base

class SalesFact(Base):
    __tablename__ = "sales_fact"
    id = Column(Integer, primary_key=True)
    order_id = Column(String(64))
    source_system = Column(String(64))   # fournisseur simplifié
    customer_id = Column(Integer, nullable=True)
    menu_item = Column(String(255))
    quantity = Column(Integer)
    total = Column(Float)
    gross_margin = Column(Float, default=0.0)   # <--- important
    order_date = Column(DateTime)
    is_fake = Column(Integer, default=0)
