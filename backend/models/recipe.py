#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🍳 Modèle : Recipe (Délice’Go v14.x FINAL — ORM 2.0 Stable)
------------------------------------------------------------
Recette associée à un produit vendable (MenuItem).

Relations :
 - MenuItem (1:1)
 - RecipeIngredient (1:N)

Compatible :
 - SQLAlchemy 2.0 (Mapped[...] strict)
 - Alembic autogenerate
 - validate_schema.py
============================================================
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text

# Base ORM unique
from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.menu_item import MenuItem
    from backend.models.recipe_ingredient import RecipeIngredient


class Recipe(Base):
    """
    Table : recipes
    Recette complète associée à un produit vendable (MenuItem).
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
    # Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="ID unique de la recette",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        comment="Nom complet de la recette",
    )

    description: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Description détaillée / instructions",
    )

    # ============================================================
    # Horodatage
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    # Foreign key vers `menu_items` pour permettre l'instanciation
    # via `menu_item_id` (utilisé par les fixtures/tests).
    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="FK vers menu_items.id",
    )

    # NOTE: keep `menu_item_id` column for lookups, but do NOT define a
    # relationship here because `MenuItem` already has a `recipe` relationship
    # that references `recipes.id`. Defining relationships on both sides with
    # reciprocal foreign keys creates a direction/ambiguity issue during
    # mapper configuration. Access related MenuItem via queries when needed.

    recipe_ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Ingrédients de la recette (1:N).",
    )

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def total_cost(self) -> Decimal:
        """Somme des coûts des RecipeIngredient."""
        try:
            total = Decimal("0.00")
            for ri in self.recipe_ingredients or []:
                if hasattr(ri, "total_cost"):
                    val = ri.total_cost() or Decimal("0.00")
                    total += Decimal(val)
            return total.quantize(Decimal("0.01"))
        except Exception:
            return Decimal("0.00")

    def ingredient_count(self) -> int:
        return len(self.recipe_ingredients or [])

    def average_ingredient_cost(self) -> float:
        total = float(self.total_cost() or 0.0)
        count = self.ingredient_count()
        return round(total / count, 2) if count else 0.0

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": None,
            "ingredient_count": self.ingredient_count(),
            "total_cost": float(self.total_cost() or 0.0),
            "average_ingredient_cost": self.average_ingredient_cost(),
            "ingredients": [
                ri.as_dict()
                for ri in (self.recipe_ingredients or [])
                if hasattr(ri, "as_dict")
            ],
            "created_at": (
                self.created_at.isoformat() if self.created_at else None
            ),
            "updated_at": (
                self.updated_at.isoformat() if self.updated_at else None
            ),
        }

    # ============================================================
    # Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<Recipe(id={self.id}, name='{self.name}', "
            f"ingredients={self.ingredient_count()}, "
            f"total_cost={self.total_cost():.2f})>"
        )
