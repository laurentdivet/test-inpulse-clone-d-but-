"""
Modèle : MenuItem
Représente un produit vendable (ex : Pizza Margherita, Tiramisu...).
Connecté à ses recettes, ventes, prévisions et commandes.
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class MenuItem(Base):
    __tablename__ = "menu_items"

    # === Colonnes ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    name = sa.Column(sa.String(255), nullable=False, unique=True, index=True)
    category = sa.Column(sa.String(100), nullable=True)
    selling_price = sa.Column(sa.Float, nullable=False, server_default="0.0")

    recipe_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("recipes.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
    )

    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())
    updated_at = sa.Column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )

    # === Relations ===
    recipe = orm.relationship(
        "Recipe",
        back_populates="menu_item",
        foreign_keys=[recipe_id],
        lazy="joined",
    )

    order_items = orm.relationship(
        "OrderItem",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    sales = orm.relationship(
        "Sale",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    sales_forecasts = orm.relationship(
        "SalesForecast",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    forecast_details = orm.relationship(
        "ForecastDetail",
        back_populates="menu_item",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # === Méthodes utilitaires ===
    def gross_margin(self, recipe_cost: float | None = None) -> float:
        """Calcule la marge brute du produit à partir du coût de recette."""
        if recipe_cost is None or recipe_cost == 0:
            return self.selling_price
        return round(self.selling_price - recipe_cost, 2)

    def gross_margin_rate(self, recipe_cost: float | None = None) -> float:
        """Calcule le taux de marge brute (en %)."""
        if recipe_cost is None or recipe_cost == 0:
            return 100.0
        margin = self.selling_price - recipe_cost
        return round((margin / self.selling_price) * 100, 2) if self.selling_price else 0.0

    # === Représentation ===
    def __repr__(self):
        return (
            f"<MenuItem(id={self.id}, name='{self.name}', "
            f"category='{self.category}', price={self.selling_price})>"
        )
