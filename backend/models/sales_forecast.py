# models/sales_forecast.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from db import Base

class SalesForecast(Base):
    __tablename__ = "sales_forecasts"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    # FK ajoutée et validée
    menu_item_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("menu_items.id"),
        nullable=False,
        index=True,
    )
    date = sa.Column(sa.Date, nullable=False, index=True)
    predicted_sales = sa.Column(sa.Float, nullable=False)
    horizon = sa.Column(sa.Integer, nullable=False, server_default="7", index=True)
    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())

    menu_item = relationship("MenuItem", back_populates="forecasts")

    __table_args__ = (
        sa.Index("ix_sales_forecasts_date_horizon", "date", "horizon"),
    )
