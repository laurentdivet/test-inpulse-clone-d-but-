import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class SalesForecast(Base):
    __tablename__ = "sales_forecasts"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    menu_item_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("menu_items.id")
    )
    date = sa.Column(sa.DateTime, nullable=False)
    horizon = sa.Column(sa.Integer, server_default="7")
    predicted_sales = sa.Column(sa.Float, nullable=False)
    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())

    # Relations
    menu_item = orm.relationship("MenuItem", back_populates="forecasts")
