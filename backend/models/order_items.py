"""
Modèle : OrderItem
Représente une ligne d'article dans une commande.
Chaque ligne relie un produit (MenuItem) à une commande (Order).
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class OrderItem(Base):
    __tablename__ = "order_items"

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
    unit_price = sa.Column(sa.Float, nullable=False, server_default="0.0")
    total_price = sa.Column(sa.Float, nullable=False, server_default="0.0")

    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())

    # === Relations ORM ===
    order = orm.relationship("Order", back_populates="order_items", lazy="joined")
    menu_item = orm.relationship("MenuItem", back_populates="order_items", lazy="joined")

    # === Méthodes utilitaires ===
    def compute_total(self):
        """Calcule automatiquement le total de la ligne (qty × prix unitaire)."""
        self.total_price = round((self.quantity or 0) * (self.unit_price or 0.0), 2)

    def as_dict(self):
        """Retourne la ligne sous forme de dictionnaire (utile pour API ou dashboard)."""
        return {
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "total_price": self.total_price,
        }

    # === Représentation ===
    def __repr__(self):
        return (
            f"<OrderItem(id={self.id}, order_id={self.order_id}, "
            f"menu_item_id={self.menu_item_id}, qty={self.quantity}, "
            f"unit_price={self.unit_price}, total={self.total_price})>"
        )
