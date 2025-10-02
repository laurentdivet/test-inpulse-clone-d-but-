from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from backend.db.database import Base

class Ingredient(Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False)
    unit = Column(String(50))
    unit_price = Column(Float, default=0.0)

    recipes = relationship("Recipe", back_populates="ingredient")
