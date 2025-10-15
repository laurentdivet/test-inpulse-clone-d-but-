#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🍽️ Modèle : MenuItem (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Représente un produit vendable (plat, dessert, boisson...),
lié à sa recette, son fournisseur, ses ventes et prévisions.

Inclut :
 - coût de revient (compute_recipe_cost)
 - marge brute et taux de marge
 - intégration complète avec recettes, ventes, commandes, forecasts
 - lots de production (ProductionBatch)
 - nomenclatures (BOM)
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
    Produit vendable (ex: Pizza Margherita, Tiramisu, Boisson...).
    Relié à sa recette, son fournisseur et aux flux de vente.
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

    # =====================================================
    # 🧱 Colonnes principales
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
        index=True,
        comment="Nom commercial du produit (ex: Pizza Margherita)",
    )

    ean: Mapped[str | None] = mapped_column(
        sa.String(13, collation="utf8mb4_unicode_ci"),
        nullable=True,
        unique=True,
        index=True,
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

    cost_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Coût de revient (€) – calculé ou saisi manuellement",
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="Produit actif (1) ou désactivé (0)",
    )

    # =====================================================
    # 🔑 Clés étrangères
    # =====================================================
    recipe_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("recipes.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Recette associée (relation 1:1 pratique)",
    )

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Fournisseur principal du produit (optionnel)",
    )

    # =====================================================
    # 🕓 Métadonnées
    # =====================================================
    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="Date de création du produit",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour du produit",
    )

    # =====================================================
    # 🔗 Relations ORM
    # =====================================================
    recipe: Mapped["Recipe | None"] = relationship(
        "Recipe",
        back_populates="menu_item",
        foreign_keys="[MenuItem.recipe_id]",  # évite AmbiguousForeignKeysError
        uselist=False,
        lazy="selectin",
        doc="Recette associée à ce produit vendable.",
    )

    supplier: Mapped["Supplier | None"] = relationship(
        "Supplier",
        back_populates="menu_items",
        lazy="selectin",
        doc="Fournisseur principal du produit.",
    )

    order_items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lignes de commandes internes contenant ce produit.",
    )

    customer_order_items: Mapped[list["CustomerOrderItem"]] = relationship(
        "CustomerOrderItem",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lignes de commande e-commerce (front public).",
    )

    sales: Mapped[list["Sale"]] = relationship(
        "Sale",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Historique des ventes associées à ce produit.",
    )

    sales_forecasts: Mapped[list["SalesForecast"]] = relationship(
        "SalesForecast",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Prévisions de ventes agrégées liées à ce produit.",
    )

    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Prévisions détaillées par jour / magasin.",
    )

    production_batches: Mapped[list["ProductionBatch"]] = relationship(
        "ProductionBatch",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lots de production liés à ce produit vendable (fabrication interne).",
    )

    # --- BOM (Bill of Materials) / nomenclatures de production ---
    boms: Mapped[list["BOM"]] = relationship(
        "BOM",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Nomenclatures (Bill of Materials) pour fabriquer ce produit.",
    )

    # =====================================================
    # ⚙️ Méthodes utilitaires
    # =====================================================
    def compute_recipe_cost(self) -> float:
        """
        Calcule le coût total de production à partir de la recette :
        somme(quantité × coût) de chaque ingrédient.
        Si pas de recette, renvoie le cost_price existant.
        """
        try:
            if not self.recipe or not getattr(self.recipe, "recipe_ingredients", None):
                return round(float(self.cost_price or 0.0), 2)
            total = sum(ri.total_cost() for ri in self.recipe.recipe_ingredients)
            return round(total, 2)
        except Exception as e:
            print(f"[WARN] Erreur calcul coût recette ({self.name}): {e}")
            return round(float(self.cost_price or 0.0), 2)

    def gross_margin(self) -> float:
        """Marge brute (€) = prix de vente - coût de revient."""
        try:
            return round((self.selling_price or 0.0) - self.compute_recipe_cost(), 2)
        except Exception:
            return 0.0

    def gross_margin_rate(self) -> float:
        """Taux de marge brute (%) = (marge / prix de vente) × 100."""
        if not self.selling_price:
            return 0.0
        try:
            return round((self.gross_margin() / self.selling_price) * 100, 2)
        except ZeroDivisionError:
            return 0.0

    # =====================================================
    # 🧮 Sérialisation
    # =====================================================
    def as_dict(self) -> dict:
        """Représentation complète du produit (API / dashboard)."""
        cost_value = self.compute_recipe_cost()
        margin_value = (self.selling_price or 0.0) - cost_value
        return {
            "id": self.id,
            "name": self.name,
            "ean": self.ean,
            "category": self.category,
            "selling_price": float(self.selling_price or 0.0),
            "cost_price": float(cost_value),
            "gross_margin": round(margin_value, 2),
            "gross_margin_rate": self.gross_margin_rate(),
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None),
            "recipe_id": self.recipe_id,
            "recipe_name": getattr(self.recipe, "name", None),
            "is_active": bool(self.is_active),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # =====================================================
    # 🧾 Représentation lisible
    # =====================================================
    def __repr__(self) -> str:
        return (
            f"<MenuItem(id={self.id}, name='{self.name}', category='{self.category}', "
            f"price={self.selling_price}, cost={self.cost_price}, "
            f"margin={self.gross_margin()} €, "
            f"rate={self.gross_margin_rate()}%, "
            f"supplier_id={self.supplier_id}, recipe_id={self.recipe_id})>"
        )
