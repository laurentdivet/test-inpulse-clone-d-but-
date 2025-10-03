from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from db import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True)
    phone = Column(String(50))

    # Relation vers les commandes
    orders = relationship("Order", back_populates="customer")
