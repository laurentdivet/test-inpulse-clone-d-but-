from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from db import Base


class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)   # Ex: Pizza Margherita
    category = Column(String(100), nullable=True)             # Ex: Italien, Dessert
    selling_price = Column(Float, nullable=False)

    # ✅ Relation vers Recipe (plusieurs plats peuvent pointer vers la même recette)
    recipe_id = Column(Integer, ForeignKey("recipes.id"))
    recipe = relationship("Recipe", back_populates="menu_items")

    # ✅ Relation vers OrderItem (1 plat peut être dans plusieurs commandes)
    order_items = relationship("OrderItem", back_populates="menu_item")
