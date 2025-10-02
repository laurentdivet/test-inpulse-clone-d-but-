from sqlalchemy import Column, BigInteger, String, DECIMAL
from database import Base

class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    ean = Column(String(20), unique=True, nullable=False)  # 🔒 chaque produit a un code unique
    unit = Column(String(20), nullable=False)  # ex: kg, L, pièce
    unit_price = Column(DECIMAL(10, 2), nullable=False)
