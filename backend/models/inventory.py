from sqlalchemy import Column, Integer, String, Float
from db import Base

class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)   # anciennement item_name
    ean = Column(String(50), unique=True, index=True)  # code-barres si dispo
    quantity = Column(Float, default=0)          # anciennement stock_qty
    unit = Column(String(50), nullable=True)     # ex: kg, pièces
    cost_price = Column(Float, nullable=True)    # prix d’achat unitaire
