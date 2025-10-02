from sqlalchemy import Column, BigInteger, ForeignKey, Integer, Float, DateTime
from sqlalchemy.orm import relationship
from database import Base

class Sale(Base):
    __tablename__ = "sales"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_id = Column(BigInteger, ForeignKey("customers.id"), nullable=True)  # vente possible sans compte
    menu_item_id = Column(BigInteger, ForeignKey("menu_items.id"), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    total_price = Column(Float, nullable=False)
    sale_date = Column(DateTime, nullable=False)

    # Relations
    customer = relationship("Customer", back_populates="sales")
    menu_item = relationship("MenuItem", back_populates="sales")
