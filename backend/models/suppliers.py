# models/suppliers.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from db import Base

class Supplier(Base):
    __tablename__ = "suppliers"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    name = sa.Column(sa.String(255), nullable=False, unique=True)
    email = sa.Column(sa.String(255), index=True)
    phone = sa.Column(sa.String(50))

    ingredients = relationship("Ingredient", back_populates="supplier")
    supplier_items = relationship("SupplierItem", back_populates="supplier")
    purchases = relationship("Purchase", back_populates="supplier")
    supplier_orders = relationship("SupplierOrder", back_populates="supplier")
