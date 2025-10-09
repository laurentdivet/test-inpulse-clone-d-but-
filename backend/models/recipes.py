#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : Recipe (harmonisé DB)
------------------------------------------------------------
Représente une recette associée à un produit vendable (MenuItem).
Chaque recette contient plusieurs RecipeIngredient (ingrédients + quantités)
et permet de calculer automatiquement le coût total de production.
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Recipe(Base):
    """
    Table : recipes
    --------------------
    Contient les définitions des recettes associées aux produits vendables.
    """

    __tablename__ = "recipes"
    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_recipe_name"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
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
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la recette",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de la recette",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="recipe",
        uselist=False,  # 1 recette <-> 1 produit vendable
        lazy="joined",
        doc="Produit vendable associé à cette recette (ex: Pizza Margherita).",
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
    def total_cost(self) -> float:
        """
        Calcule le coût total de la recette :
        somme du coût total de chaque RecipeIngredient (quantité × coût unitaire × pertes).
        Retourne 0.0 en cas d'erreur ou d'ingrédients manquants.
        """
        if not self.recipe_ingredients:
            return 0.0

        try:
            total = sum(
                ri.total_cost() for ri in self.recipe_ingredients if hasattr(ri, "total_cost")
            )
            return round(total, 2)
        except Exception as e:
            print(f"[WARN] Erreur lors du calcul du coût pour '{self.name}': {e}")
            return 0.0

    def ingredient_count(self) -> int:
        """Retourne le nombre d’ingrédients utilisés dans la recette."""
        try:
            return len(self.recipe_ingredients or [])
        except Exception:
            return 0

    def as_dict(self) -> dict:
        """Retourne un dictionnaire prêt pour API / dashboard."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "ingredient_count": self.ingredient_count(),
            "total_cost": self.total_cost(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<Recipe(id={self.id}, name='{self.name}', "
            f"ingredients={self.ingredient_count()}, total_cost={self.total_cost()})>"
        )
