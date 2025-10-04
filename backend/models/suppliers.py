import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from db import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    name = sa.Column(sa.String(255), nullable=False, unique=True)
    email = sa.Column(sa.String(255))
    phone = sa.Column(sa.String(50))

    # Relations
    ingredients = orm.relationship("Ingredient", back_populates="supplier")
    purchases = orm.relationship("Purchase", back_populates="supplier")
    supplier_orders = orm.relationship("SupplierOrder", back_populates="supplier")
    supplier_items = orm.relationship("SupplierItem", back_populates="supplier")
