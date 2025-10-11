#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : Ingredient (harmonisé DB)
------------------------------------------------------------
Représente un ingrédient de base utilisé dans les recettes.
Chaque ingrédient peut provenir d’un fournisseur
et être lié à plusieurs recettes via RecipeIngredient.
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Ingredient(Base):
    """
    Table : ingredients
    -------------------
    Ingrédient de base utilisé dans les recettes.
    Chaque ingrédient peut être lié à un fournisseur principal
    et utilisé dans plusieurs recettes via RecipeIngredient.
    """

    __tablename__ = "ingredients"
    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_ingredient_name"),
        sa.Index("ix_ingredient_name", "name"),
        sa.Index("ix_ingredient_supplier_id", "supplier_id"),
        sa.Index("ix_ingredient_category", "category"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de l’ingrédient",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        index=True,
        comment="Nom de l’ingrédient (ex : Tomate Roma, Mozzarella, Saumon Label Rouge)",
    )

    category: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        server_default="Autre",
        comment="Catégorie de l’ingrédient (Poisson, Légume, Céréale, Épice, etc.)",
    )

    unit: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'g'"),
        comment="Unité de mesure (ex : g, L, pièce)",
    )

    quantity: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Quantité disponible en stock (selon l’unité de mesure)",
    )

    cost: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Coût unitaire (en EUR par unité de mesure)",
    )

    allergen: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Allergène éventuel (ex : gluten, lactose, soja)",
    )

    # ============================================================
    # 🔗 Clé étrangère fournisseur
    # ============================================================
    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Fournisseur principal associé à cet ingrédient",
    )

    # ============================================================
    # 🕓 Métadonnées
    # ============================================================
    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de l’ingrédient",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour de l’ingrédient",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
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

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def total_value(self) -> float:
        """Retourne la valeur totale du stock (quantité × coût unitaire)."""
        try:
            return round((float(self.quantity or 0.0)) * (float(self.cost or 0.0)), 2)
        except Exception:
            return 0.0

    def formatted_cost(self) -> str:
        """Retourne une version lisible du coût unitaire (ex : '2.50 €/kg')."""
        try:
            unit_display = self.unit.strip() if self.unit else "u"
            return f"{self.cost:.2f} €/{unit_display}"
        except Exception:
            return "0.00 €/u"

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================
    def as_dict(self) -> dict:
        """Retourne une représentation sérialisable (API / dashboard / export CSV)."""
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "unit": self.unit,
            "quantity": self.quantity,
            "cost": self.cost,
            "formatted_cost": self.formatted_cost(),
            "allergen": self.allergen,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None),
            "total_value": self.total_value(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<Ingredient(id={self.id}, name='{self.name}', category='{self.category}', "
            f"unit='{self.unit}', qty={self.quantity}, cost={self.cost}, "
            f"supplier_id={self.supplier_id})>"
        )
