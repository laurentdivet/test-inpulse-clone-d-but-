#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🍽️ Modèle : MenuItem (version harmonisée ORM + DB ✅)
------------------------------------------------------------
Représente un produit vendable (plat, dessert, boisson...),
lié à sa recette, son fournisseur, ses ventes et prévisions.
Inclut coût de revient, marge brute et taux de marge.
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class MenuItem(Base):
    """
    Table : menu_items
    ------------------
    Produit vendable (Pizza Margherita, Tiramisu, etc.)
    Relié à sa recette, son fournisseur et ses ventes.
    """

    __tablename__ = "menu_items"
    __module__ = "backend.models.menu_item"

    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_name"),
        sa.UniqueConstraint("ean", name="uq_ean"),
        sa.Index("ix_menuitem_name", "name"),
        sa.Index("ix_menuitem_category", "category"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # =====================================================
    # Colonnes principales
    # =====================================================
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du produit vendable",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        comment="Nom commercial du produit (ex : Pizza Margherita)",
    )

    ean: Mapped[str | None] = mapped_column(
        sa.String(13, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Code-barres EAN13 du produit conditionné (optionnel)",
    )

    category: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Catégorie culinaire (Italien, Dessert, Asiatique...)",
    )

    selling_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix de vente TTC (€)",
    )

    cost_price: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        server_default=text("0.0"),
        comment="Coût de revient (recette ou coût moyen €)",
    )

    # =====================================================
    # Clés étrangères
    # =====================================================
    recipe_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("recipes.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Recette associée au produit (1:1)",
    )

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Fournisseur principal du produit",
    )

    # =====================================================
    # Métadonnées
    # =====================================================
    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création du produit",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour du produit",
    )

    # =====================================================
    # Relations ORM
    # =====================================================
    recipe: Mapped["Recipe"] = relationship(
        "Recipe",
        back_populates="menu_item",
        uselist=False,
        lazy="joined",
        doc="Recette associée à ce produit vendable.",
    )

    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="menu_items",
        lazy="joined",
        doc="Fournisseur principal du produit.",
    )

    order_items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lignes de commande internes contenant ce produit.",
    )

    customer_order_items: Mapped[list["CustomerOrderItem"]] = relationship(
        "CustomerOrderItem",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lignes de commande client (espace public).",
    )

    sales: Mapped[list["Sale"]] = relationship(
        "Sale",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Historique des ventes associées à ce produit.",
    )

    # ✅ Harmonisé : cohérent avec SalesForecast.menu_item
    sales_forecasts: Mapped[list["SalesForecast"]] = relationship(
        "SalesForecast",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Prévisions de ventes agrégées liées à ce produit (SalesForecast).",
    )

    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Prévisions détaillées (ForecastDetail).",
    )

    # =====================================================
    # Méthodes utilitaires
    # =====================================================
    def compute_recipe_cost(self) -> float:
        """Calcule le coût total de production à partir de la recette."""
        if not self.recipe or not getattr(self.recipe, "recipe_ingredients", None):
            return round(self.cost_price or 0.0, 2)
        try:
            total = sum(ri.total_cost() for ri in self.recipe.recipe_ingredients)
            return round(total, 2)
        except Exception:
            return round(self.cost_price or 0.0, 2)

    def gross_margin(self) -> float:
        """Marge brute (€) = prix de vente - coût de revient."""
        cost = self.compute_recipe_cost()
        return round((self.selling_price or 0.0) - cost, 2)

    def gross_margin_rate(self) -> float:
        """Taux de marge brute (%) = (marge / prix de vente) × 100."""
        if not self.selling_price:
            return 0.0
        margin = self.gross_margin()
        return round((margin / self.selling_price) * 100, 2)

    def as_dict(self) -> dict:
        """Résumé complet du produit pour API/dashboard."""
        cost_value = self.compute_recipe_cost()
        margin_value = (self.selling_price or 0.0) - cost_value
        return {
            "id": self.id,
            "name": self.name,
            "ean": self.ean,
            "category": self.category,
            "selling_price": self.selling_price,
            "cost_price": cost_value,
            "gross_margin": round(margin_value, 2),
            "gross_margin_rate": self.gross_margin_rate(),
            "supplier_id": self.supplier_id,
            "recipe_id": self.recipe_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<MenuItem(id={self.id}, name='{self.name}', category='{self.category}', "
            f"price={self.selling_price}, cost={self.cost_price}, "
            f"supplier_id={self.supplier_id}, recipe_id={self.recipe_id})>"
        )
