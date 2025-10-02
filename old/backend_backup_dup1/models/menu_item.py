from sqlalchemy import Column, BigInteger, String, Float
from sqlalchemy.orm import relationship
from database import Base

class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    category = Column(String(100), nullable=False)
    selling_price = Column(Float, nullable=False)

    # Relations
    order_items = relationship("OrderItem", back_populates="menu_item")
    recipes = relationship("Recipe", back_populates="menu_item", cascade="all, delete-orphan")
