"""
Modèle : MenuItem
----------------------------------------
Représente un produit vendable (ex : Pizza Margherita, Tiramisu...).
Connecté à sa recette, ses ventes, ses prévisions et son fournisseur.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db import Base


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
        comment="Nom commercial du produit (ex: Pizza Margherita)",
    )

    category: Mapped[str | None] = mapped_column(
        sa.String(100),
        nullable=True,
        comment="Catégorie culinaire (Italien, Dessert, Asiatique...)",
    )

    selling_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default="0.0",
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

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        comment="Date de création du produit",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        comment="Dernière mise à jour du produit",
    )

    # === Relations ORM ===
    recipe: Mapped["Recipe"] = relationship(
        "Recipe",
        back_populates="menu_item",   # ✅ cohérence avec Recipe.menu_item
        uselist=False,                # 1 produit → 1 recette unique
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
        doc="Détails des prévisions (ex : météo, jour, canal).",
    )

    # === Méthodes utilitaires ===
    def compute_recipe_cost(self) -> float:
        """Calcule le coût total de production basé sur la recette associée."""
        if not self.recipe or not getattr(self.recipe, "recipe_ingredients", None):
            return 0.0

        total = sum(ri.total_cost() for ri in self.recipe.recipe_ingredients)
        return round(total, 2)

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
            "category": self.category,
            "selling_price": self.selling_price,
            "recipe_cost": self.compute_recipe_cost(),
            "gross_margin": self.gross_margin(),
            "gross_margin_rate": self.gross_margin_rate(),
        }

    # === Représentation ===
    def __repr__(self):
        return (
            f"<MenuItem(id={self.id}, name='{self.name}', category='{self.category}', "
            f"price={self.selling_price}, supplier_id={self.supplier_id}, recipe_id={self.recipe_id})>"
        )
