"""
Modèle : Sale
Représente une ligne de vente individuelle, issue d’une commande client.
Permet le calcul de chiffre d’affaires, marges et intégration aux prévisions.
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class Sale(Base):
    __tablename__ = "sales"

    # === Colonnes principales ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    order_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("orders.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )

    menu_item_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("menu_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
    )

    quantity = sa.Column(sa.Integer, nullable=False, server_default="1")
    revenue = sa.Column(sa.Float, nullable=False, server_default="0")
    gross_margin = sa.Column(sa.Float, nullable=True)
    sale_date = sa.Column(sa.Date, nullable=False, server_default=func.current_date())
    source_system = sa.Column(
        sa.String(100),
        nullable=True,
        comment="Source d'importation ou POS (e.g. Square, Deliverect, CSV...)"
    )

    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())
    updated_at = sa.Column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp()
    )

    # === Relations ===
    order = orm.relationship("Order", back_populates="sales", lazy="joined")
    menu_item = orm.relationship("MenuItem", back_populates="sales", lazy="joined")

    # === Méthodes utilitaires ===
    def compute_margin(self, recipe_cost: float | None = None):
        """Calcule la marge brute à partir du coût de recette."""
        if recipe_cost is not None:
            self.gross_margin = round(self.revenue - recipe_cost, 2)
        else:
            self.gross_margin = self.revenue

    def margin_rate(self, recipe_cost: float | None = None) -> float:
        """Retourne le taux de marge brute (%)."""
        if recipe_cost is None or self.revenue == 0:
            return 100.0
        margin = self.revenue - recipe_cost
        return round((margin / self.revenue) * 100, 2)

    # === Représentation ===
    def __repr__(self):
        return (
            f"<Sale(id={self.id}, order_id={self.order_id}, menu_item_id={self.menu_item_id}, "
            f"quantity={self.quantity}, revenue={self.revenue}, gross_margin={self.gross_margin})>"
        )
