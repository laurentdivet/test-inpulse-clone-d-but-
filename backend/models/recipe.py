#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🍳 Modèle : Recipe (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Représente une recette associée à un produit vendable (MenuItem).

Chaque recette contient plusieurs RecipeIngredient (ingrédients + quantités)
et permet de calculer automatiquement le coût total de production.

Relations :
 - MenuItem → recette principale du produit vendu (FK : menu_items.recipe_id)
 - RecipeIngredient → liste des ingrédients et quantités
============================================================
"""

from __future__ import annotations
from decimal import Decimal
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Recipe(Base):
    """
    Table : recipes
    ----------------
    Contient les définitions des recettes associées aux produits vendables.
    """

    __tablename__ = "recipes"
    __module__ = "backend.models.recipe"

    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_recipe_name"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la recette",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        comment="Nom de la recette (ex: Pizza Margherita, Sauce Tomate Maison)",
    )

    description: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Description libre ou instructions de préparation",
    )

    # ============================================================
    # 🕒 Métadonnées
    # ============================================================
    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la recette",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de la recette",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    menu_item: Mapped["MenuItem | None"] = relationship(
        "MenuItem",
        back_populates="recipe",
        uselist=False,
        lazy="selectin",
        doc="Produit vendable associé à cette recette (relation 1↔1).",
    )

    recipe_ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Ingrédients utilisés dans cette recette et leurs quantités.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def total_cost(self) -> Decimal:
        """
        Calcule le coût total de la recette :
        Somme du coût total de chaque RecipeIngredient.
        Retourne Decimal('0.00') si aucune donnée ou erreur.
        """
        try:
            if not self.recipe_ingredients:
                return Decimal("0.00")
            total = sum(
                (ri.total_cost() or Decimal("0.00"))
                for ri in self.recipe_ingredients
                if hasattr(ri, "total_cost")
            )
            return Decimal(total).quantize(Decimal("0.01"))
        except Exception as e:
            print(f"[WARN] Erreur calcul coût recette '{self.name}': {e}")
            return Decimal("0.00")

    def ingredient_count(self) -> int:
        """Retourne le nombre total d’ingrédients utilisés dans la recette."""
        return len(self.recipe_ingredients or [])

    def average_ingredient_cost(self) -> float:
        """Retourne le coût moyen par ingrédient (utile pour les statistiques)."""
        count = self.ingredient_count()
        total = float(self.total_cost() or 0.0)
        return round(total / count, 2) if count > 0 else 0.0

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================
    def as_dict(self) -> dict:
        """Retourne une version sérialisable pour API ou dashboard."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "menu_item_id": getattr(self.menu_item, "id", None),
            "menu_item_name": getattr(self.menu_item, "name", None),
            "ingredient_count": self.ingredient_count(),
            "total_cost": float(self.total_cost() or 0.0),
            "average_ingredient_cost": self.average_ingredient_cost(),
            "ingredients": [
                ri.as_dict() for ri in self.recipe_ingredients
            ] if self.recipe_ingredients else [],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<Recipe(id={self.id}, name='{self.name}', "
            f"ingredients={self.ingredient_count()}, "
            f"total_cost={self.total_cost():.2f} €)>"
        )
