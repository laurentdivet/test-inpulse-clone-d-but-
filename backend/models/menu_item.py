"""
============================================================
Modèle : MenuItem
------------------------------------------------------------
Représente un produit vendable (ex : Pizza Margherita, Tiramisu...).
Connecté à sa recette, ses ventes, ses prévisions et son fournisseur.
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class MenuItem(Base):
    __tablename__ = "menu_items"

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du produit vendable",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255),
        nullable=False,
        unique=True,
        index=True,
        comment="Nom commercial du produit (ex : Pizza Margherita)",
    )

    ean: Mapped[str | None] = mapped_column(
        sa.String(20),
        nullable=True,
        unique=True,
        index=True,
        comment="Code-barres EAN/UPC du produit (optionnel, pour import POS/API)",
    )

    category: Mapped[str | None] = mapped_column(
        sa.String(100),
        nullable=True,
        comment="Catégorie culinaire (Italien, Dessert, Asiatique...)",
    )

    selling_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix de vente TTC (€)",
    )

    # === Clés étrangères ===
    recipe_id: Mapped[int | None] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("recipes.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Recette associée au produit (1:1)",
    )

    supplier_id: Mapped[int | None] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Fournisseur principal de ce produit",
    )

    # === Métadonnées ===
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

    # === Relations ORM ===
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
        doc="Lignes de commande contenant ce produit.",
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
        doc="Prévisions agrégées de ventes pour ce produit.",
    )

    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Détails des prévisions (ventes journalières, météo, etc.).",
    )

    # === Méthodes utilitaires ===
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

    def __repr__(self):
        return (
            f"<MenuItem(id={self.id}, name='{self.name}', ean='{self.ean}', "
            f"category='{self.category}', price={self.selling_price}, "
            f"supplier_id={self.supplier_id}, recipe_id={self.recipe_id})>"
        )
