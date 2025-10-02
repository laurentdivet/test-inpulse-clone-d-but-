from sqlalchemy import Column, BigInteger, ForeignKey, DECIMAL
from sqlalchemy.orm import relationship
from database import Base

class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    menu_item_id = Column(BigInteger, ForeignKey("menu_items.id"), nullable=False)
    ingredient_id = Column(BigInteger, ForeignKey("ingredients.id"), nullable=False)
    quantity = Column(DECIMAL(10, 2), nullable=False)  # quantité utilisée pour 1 portion

    # Relations
    menu_item = relationship("MenuItem", back_populates="recipes")
    ingredient = relationship("Ingredient", back_populates="recipes")
