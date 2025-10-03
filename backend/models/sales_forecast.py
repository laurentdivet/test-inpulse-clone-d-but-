# backend/models/sales_forecast.py
from sqlalchemy import Column, Integer, Date, Float, DateTime, func
from db import Base

class SalesForecast(Base):
    __tablename__ = "sales_forecasts"  # ⚠️ bien mettre le S

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False)
    predicted_sales = Column(Float, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
