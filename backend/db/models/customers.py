from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from backend.db.database import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True)
    phone = Column(String(50))

    orders = relationship("Order", back_populates="customer")
