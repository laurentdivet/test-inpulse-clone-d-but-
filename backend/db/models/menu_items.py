from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from backend.db.database import Base

class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False)
    category = Column(String(100))
    selling_price = Column(Float, nullable=False)

    order_items = relationship("OrderItem", back_populates="menu_item")
    recipes = relationship("Recipe", back_populates="menu_item")
