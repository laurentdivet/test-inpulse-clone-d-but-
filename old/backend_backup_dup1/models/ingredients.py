from sqlalchemy import Column, BigInteger, String, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Ingredient(Base):
    __tablename__ = "ingredients"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, unique=True)
    unit = Column(String(50), nullable=False)  # ex: kg, L, pièce
    unit_cost = Column(DECIMAL(10, 2), nullable=False)

    # Relations
    forecasts = relationship("ForecastSale", back_populates="ingredient")
    recipes = relationship("Recipe", back_populates="ingredient")


class ForecastSale(Base):
    __tablename__ = "forecast_sales"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    ingredient_id = Column(BigInteger, ForeignKey("ingredients.id"), nullable=False)
    period = Column(BigInteger, nullable=False)  # horizon (7, 15, 30 jours…)
    forecast_qty = Column(DECIMAL(10, 2), nullable=False)

    # Relations
    ingredient = relationship("Ingredient", back_populates="forecasts")
