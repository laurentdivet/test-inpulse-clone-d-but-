"""
Modèle : Ingredient
----------------------------------------
Représente un ingrédient de base utilisé dans les recettes.
Chaque ingrédient peut provenir d’un fournisseur
et être lié à plusieurs recettes via RecipeIngredient.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db import Base


class Ingredient(Base):
    __tablename__ = "ingredients"

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de l’ingrédient",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255),
        nullable=False,
        unique=True,
        index=True,
        comment="Nom de l’ingrédient (ex : Tomate Roma, Mozzarella, Saumon Label Rouge)",
    )

    unit: Mapped[str] = mapped_column(
        sa.String(50),
        nullable=False,
        server_default="g",
        comment="Unité de mesure de l’ingrédient (ex : g, L, pièce)",
    )

    quantity: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default="0",
        comment="Quantité disponible en stock (selon l’unité de mesure)",
    )

    cost: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default="0",
        comment="Coût unitaire (en EUR par unité de mesure)",
    )

    allergen: Mapped[str | None] = mapped_column(
        sa.String(255),
        nullable=True,
        comment="Allergène éventuel (ex : gluten, lactose, soja)",
    )

    # === Relation fournisseur ===
    supplier_id: Mapped[int | None] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Fournisseur principal associé à l’ingrédient",
    )

    # === Métadonnées ===
    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de l’ingrédient",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        comment="Date de dernière mise à jour de l’ingrédient",
    )

    # === Relations ORM ===
    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="ingredients",
        lazy="joined",
        doc="Fournisseur principal de cet ingrédient.",
    )

    recipe_ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        "RecipeIngredient",
        back_populates="ingredient",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Liste des recettes utilisant cet ingrédient.",
    )

    # === Méthodes utilitaires ===
    def total_value(self) -> float:
        """Retourne la valeur totale du stock pour cet ingrédient (quantité × coût)."""
        try:
            return round((self.quantity or 0.0) * (self.cost or 0.0), 2)
        except Exception:
            return 0.0

    def formatted_cost(self) -> str:
        """Retourne une version lisible du coût (ex : '2.50 €/kg')."""
        return f"{self.cost:.2f} €/ {self.unit}"

    def as_dict(self) -> dict:
        """Retourne une représentation simplifiée pour API, dashboard ou export CSV."""
        return {
            "id": self.id,
            "name": self.name,
            "unit": self.unit,
            "quantity": self.quantity,
            "cost": self.cost,
            "formatted_cost": self.formatted_cost(),
            "allergen": self.allergen,
            "supplier_id": self.supplier_id,
            "total_value": self.total_value(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # === Représentation ===
    def __repr__(self) -> str:
        return (
            f"<Ingredient(id={self.id}, name='{self.name}', unit='{self.unit}', "
            f"qty={self.quantity}, cost={self.cost}, supplier_id={self.supplier_id})>"
        )
