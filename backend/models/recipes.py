"""
Modèle : Recipe
----------------------------------------
Représente une recette associée à un produit vendable (MenuItem).
Chaque recette contient plusieurs RecipeIngredient (ingrédients + quantités)
et permet de calculer automatiquement le coût total de production.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db import Base


class Recipe(Base):
    __tablename__ = "recipes"

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la recette",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255),
        nullable=False,
        unique=True,
        index=True,
        comment="Nom de la recette (ex: Pizza Margherita, Sauce Tomate Maison)",
    )

    description: Mapped[str | None] = mapped_column(
        sa.Text,
        nullable=True,
        comment="Description libre ou instructions de préparation",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la recette",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        comment="Dernière mise à jour de la recette",
    )

    # === Relations ORM ===
    # 🔗 Lien 1–1 avec MenuItem
    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="recipe",
        uselist=False,  # ✅ une recette correspond à un seul produit vendable
        lazy="joined",
        doc="Produit vendable associé à cette recette (ex: Pizza Margherita).",
    )

    # 🔗 Lien 1–N avec RecipeIngredient
    recipe_ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Ingrédients utilisés dans cette recette et leurs quantités.",
    )

    # === Méthodes utilitaires ===
    def total_cost(self) -> float:
        """Calcule le coût total de la recette (somme des coûts ingrédients × quantités)."""
        if not self.recipe_ingredients:
            return 0.0

        total = 0.0
        for ri in self.recipe_ingredients:
            try:
                total += ri.total_cost()
            except Exception as e:
                # ⚙️ robustesse : ignore les erreurs d'ingrédients manquants
                print(f"[WARN] Ignored ingredient error in recipe {self.name}: {e}")
                continue

        return round(total, 2)

    def ingredient_count(self) -> int:
        """Retourne le nombre d’ingrédients utilisés."""
        return len(self.recipe_ingredients or [])

    def as_dict(self) -> dict:
        """Retourne un dictionnaire simplifié pour API ou dashboard."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "ingredient_count": self.ingredient_count(),
            "total_cost": self.total_cost(),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    # === Représentation ===
    def __repr__(self) -> str:
        return (
            f"<Recipe(id={self.id}, name='{self.name}', "
            f"ingredients={self.ingredient_count()}, total_cost={self.total_cost()})>"
        )
