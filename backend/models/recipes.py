from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from db import Base


class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)   # Ex: Recette Pizza Margherita

    # ✅ Relation vers MenuItem (1 recette peut être reliée à 1 ou plusieurs plats)
    menu_items = relationship("MenuItem", back_populates="recipe")

    # ✅ Relation vers RecipeIngredient (table de liaison ingrédients <-> recette)
    ingredients = relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan"
    )
