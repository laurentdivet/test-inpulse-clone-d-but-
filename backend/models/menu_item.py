#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🍽️ Modèle : MenuItem (harmonisé DB + cohérence ORM totale)
------------------------------------------------------------
Représente un produit vendable (ex : Pizza Margherita, Tiramisu...).
Connecté à sa recette, son fournisseur, ses ventes, ses commandes
et ses prévisions (Forecast / ForecastDetail / SalesForecast).
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class MenuItem(Base):
    """
    Table : menu_items
    ------------------
    Produit vendable : un plat, dessert, boisson...
    Relié à une recette (pour le coût), un fournisseur et ses ventes.
    """

    __tablename__ = "menu_items"
    __module__ = "backend.models.menu_item"
    __table_args__ = (
        sa.UniqueConstraint("name", name="uq_menuitem_name"),
        sa.UniqueConstraint("ean", name="uq_menuitem_ean"),
        sa.Index("ix_menuitem_name", "name"),
        sa.Index("ix_menuitem_category", "category"),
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
        comment="Identifiant unique du produit vendable",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        unique=True,
        comment="Nom commercial du produit (ex : Pizza Margherita)",
    )

    ean: Mapped[str | None] = mapped_column(
        sa.String(20, collation="utf8mb4_unicode_ci"),
        nullable=True,
        unique=True,
        comment="Code-barres EAN/UPC du produit (optionnel, pour import POS/API)",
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

    # ============================================================
    # 🔗 Clés étrangères
    # ============================================================
    recipe_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("recipes.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Recette associée au produit (1:1).",
    )

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Fournisseur principal du produit (optionnel).",
    )

    # ============================================================
    # 🕓 Métadonnées
    # ============================================================
    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création du produit.",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour du produit.",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    # --- Recette associée ---
    recipe: Mapped["Recipe"] = relationship(
        "Recipe",
        back_populates="menu_item",
        uselist=False,
        lazy="joined",
        doc="Recette associée à ce produit vendable.",
    )

    # --- Fournisseur principal ---
    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="menu_items",
        lazy="joined",
        doc="Fournisseur principal du produit.",
    )

    # --- Lignes de commande ---
    order_items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lignes de commande contenant ce produit.",
    )

    # --- Historique des ventes ---
    sales: Mapped[list["Sale"]] = relationship(
        "Sale",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Historique des ventes associées à ce produit.",
    )

    # --- Prévisions agrégées ---
    sales_forecasts: Mapped[list["SalesForecast"]] = relationship(
        "SalesForecast",
        back_populates="menu_item",     # ✅ corrélé avec SalesForecast.menu_item
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Prévisions agrégées de ventes pour ce produit (SalesForecast).",
    )

    # --- Détails de prévisions ---
    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="menu_item",     # ✅ corrélé avec ForecastDetail.menu_item
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Prévisions détaillées (jour + produit + magasin).",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def compute_recipe_cost(self) -> float:
        """Calcule le coût total de production basé sur la recette associée."""
        if not self.recipe or not getattr(self.recipe, "recipe_ingredients", None):
            return 0.0
        try:
            total = sum(ri.total_cost() for ri in self.recipe.recipe_ingredients)
            return round(total, 2)
        except Exception:
            return 0.0

    def gross_margin(self) -> float:
        """Calcule la marge brute (€) = prix de vente - coût recette."""
        cost = self.compute_recipe_cost()
        return round((self.selling_price or 0.0) - cost, 2)

    def gross_margin_rate(self) -> float:
        """Calcule le taux de marge brute (%) = (marge / prix de vente) × 100."""
        if not self.selling_price:
            return 0.0
        margin = self.gross_margin()
        return round((margin / self.selling_price) * 100, 2)

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================
    def as_dict(self) -> dict:
        """Retourne un résumé complet pour API ou dashboard."""
        return {
            "id": self.id,
            "name": self.name,
            "ean": self.ean,
            "category": self.category,
            "selling_price": self.selling_price,
            "recipe_cost": self.compute_recipe_cost(),
            "gross_margin": self.gross_margin(),
            "gross_margin_rate": self.gross_margin_rate(),
            "supplier_id": self.supplier_id,
            "recipe_id": self.recipe_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<MenuItem(id={self.id}, name='{self.name}', ean='{self.ean}', "
            f"category='{self.category}', price={self.selling_price}, "
            f"supplier_id={self.supplier_id}, recipe_id={self.recipe_id})>"
        )
