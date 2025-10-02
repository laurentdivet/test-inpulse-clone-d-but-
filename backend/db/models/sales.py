from sqlalchemy import Column, Integer, Date, Float, ForeignKey
from backend.db.database import Base

class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    menu_item_id = Column(Integer, ForeignKey("menu_items.id"), nullable=False)
    quantity = Column(Integer, default=1)
    total = Column(Float, nullable=False)
    sale_date = Column(Date, nullable=False)
