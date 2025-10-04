# models/customer.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from db import Base

class Customer(Base):
    __tablename__ = "customers"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    name = sa.Column(sa.String(255), nullable=False)
    email = sa.Column(sa.String(255), index=True)

    orders = relationship("Order", back_populates="customer")
