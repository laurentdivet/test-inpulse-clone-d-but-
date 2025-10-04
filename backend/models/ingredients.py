"""
Modèle : Ingredient
Représente un ingrédient de base utilisé dans les recettes.
Chaque ingrédient peut provenir d’un fournisseur et être lié à plusieurs recettes via RecipeIngredient.
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class Ingredient(Base):
    __tablename__ = "ingredients"

    # === Colonnes principales ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    name = sa.Column(sa.String(255), nullable=False, unique=True, index=True)
    unit = sa.Column(sa.String(50), nullable=False, server_default="g")
    quantity = sa.Column(sa.Float, nullable=False, server_default="0")
    cost = sa.Column(sa.Float, nullable=False, server_default="0")
    allergen = sa.Column(sa.String(255), nullable=True)  # Ex : "gluten", "lactose"

    # === Relation fournisseur ===
    supplier_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
    )

    # === Métadonnées ===
    created_at = sa.Column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
    )
    updated_at = sa.Column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )

    # === Relations ORM ===
    supplier = orm.relationship("Supplier", back_populates="ingredients")

    recipe_ingredients = orm.relationship(
        "RecipeIngredient",
        back_populates="ingredient",
        cascade="all, delete-orphan",
    )

    # === Méthodes utilitaires ===
    def total_value(self):
        """Retourne la valeur totale en stock pour cet ingrédient."""
        return round((self.quantity or 0.0) * (self.cost or 0.0), 2)

    def __repr__(self):
        return (
            f"<Ingredient(id={self.id}, name='{self.name}', "
            f"unit='{self.unit}', quantity={self.quantity}, cost={self.cost}, "
            f"supplier_id={self.supplier_id})>"
        )
