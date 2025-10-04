import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from db import Base


class Customer(Base):
    __tablename__ = "customers"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    name = sa.Column(sa.String(255), nullable=False)
    email = sa.Column(sa.String(255), unique=True)

    # Relations
    orders = orm.relationship("Order", back_populates="customer")
