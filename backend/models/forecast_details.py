from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from db import Base


class Ingredient(Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False, index=True)  # nom unique + indexé
    quantity = Column(Float, default=0.0, nullable=False)                # stock dispo
    unit = Column(String(50), default="g", nullable=False)               # unité par défaut
    cost = Column(Float, nullable=False, default=0.0)                    # coût unitaire
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True)

    # Relation vers Supplier
    supplier = relationship("Supplier", back_populates="ingredients")

    # Relation vers RecipeIngredient (table de liaison)
    recipe_links = relationship(
        "RecipeIngredient",
        back_populates="ingredient",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Ingredient(id={self.id}, name='{self.name}', quantity={self.quantity}, unit='{self.unit}', cost={self.cost})>"
