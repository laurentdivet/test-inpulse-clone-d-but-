import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from db import Base


class Sale(Base):
    __tablename__ = "sales"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    order_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("orders.id")
    )
    revenue = sa.Column(sa.Float, nullable=False)
    gross_margin = sa.Column(sa.Float, nullable=False)

    # Relations
    order = orm.relationship("Order", back_populates="sales")
