# backend/models/sales_forecast.py
from sqlalchemy import Column, Integer, Float, Date
from db import Base

class SalesForecast(Base):
    __tablename__ = "sales_forecast"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False)
    predicted_sales = Column(Float, nullable=False)
