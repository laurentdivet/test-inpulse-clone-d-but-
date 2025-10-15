#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🥦 Modèle : Ingredient (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Représente un ingrédient de base utilisé dans les recettes,
BOM (Bill of Materials) et préparations internes.

Chaque ingrédient :
 - peut provenir d’un fournisseur principal,
 - est lié à un article d’inventaire,
 - est utilisé dans plusieurs recettes (RecipeIngredient),
 - est inclus dans des nomenclatures (BOMItem).
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Ingredient(Base):
    """
    Table : ingredients
    -------------------
    Ingrédient de base utilisé dans les recettes et BOM Délice’Go.
    """

    __tablename__ = "ingredients"
    __module__ = "backend.models.ingredient"

    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_ingredient_name"),
        sa.Index("ix_ingredient_name", "name"),
        sa.Index("ix_ingredient_supplier_id", "supplier_id"),
        sa.Index("ix_ingredient_category", "category"),
        sa.Index("ix_ingredient_inventory_item_id", "inventory_item_id"),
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
        server_default=text("'Autre'"),
        comment="Catégorie de l’ingrédient (Poisson, Légume, Céréale, etc.)",
    )

    unit: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'g'"),
        comment="Unité de mesure (ex : g, L, pièce, kg)",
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
        comment="Coût unitaire (€ par unité de mesure)",
    )

    allergen: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Allergène éventuel (ex : gluten, lactose, soja)",
    )

    # ============================================================
    # 🔗 Clés étrangères
    # ============================================================

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Fournisseur principal associé à cet ingrédient",
    )

    inventory_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("inventory_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Article d’inventaire lié à cet ingrédient (s’il existe)",
    )

    # ============================================================
    # 🕓 Métadonnées
    # ============================================================

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="Date de création de l’ingrédient",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour de l’ingrédient",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    supplier: Mapped["Supplier | None"] = relationship(
        "Supplier",
        back_populates="ingredients",
        lazy="selectin",
        doc="Fournisseur principal de cet ingrédient.",
    )

    inventory_item: Mapped["InventoryItem | None"] = relationship(
        "InventoryItem",
        lazy="selectin",
        doc="Article d’inventaire correspondant à cet ingrédient (optionnel).",
    )

    recipe_ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        "RecipeIngredient",
        back_populates="ingredient",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Recettes utilisant cet ingrédient.",
    )

    bom_items: Mapped[list["BOMItem"]] = relationship(
        "BOMItem",
        back_populates="ingredient",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Éléments de nomenclature (BOMItem) contenant cet ingrédient.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def total_value(self) -> float:
        """Retourne la valeur totale du stock (quantité × coût unitaire)."""
        try:
            return round(float(self.quantity or 0.0) * float(self.cost or 0.0), 2)
        except Exception:
            return 0.0

    def formatted_cost(self) -> str:
        """Retourne une version lisible du coût unitaire (ex : '2.50 €/kg')."""
        unit_display = (self.unit or "u").strip()
        try:
            return f"{float(self.cost):.2f} €/{unit_display}"
        except Exception:
            return f"0.00 €/{unit_display}"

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
            "quantity": float(self.quantity or 0.0),
            "cost": float(self.cost or 0.0),
            "formatted_cost": self.formatted_cost(),
            "allergen": self.allergen,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None),
            "inventory_item_id": self.inventory_item_id,
            "inventory_item_name": getattr(self.inventory_item, "name", None),
            "total_value": self.total_value(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<Ingredient(id={self.id}, name='{self.name}', "
            f"category='{self.category}', unit='{self.unit}', "
            f"qty={self.quantity}, cost={self.cost}, "
            f"supplier_id={self.supplier_id}, inventory_item_id={self.inventory_item_id})>"
        )
