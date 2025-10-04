"""
Modèle : Order
Représente une commande client (POS, e-commerce, etc.).
Peut contenir plusieurs OrderItem et être liée à plusieurs lignes de vente (Sales).
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class Order(Base):
    __tablename__ = "orders"

    # === Colonnes principales ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    customer_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("customers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
    )

    total_amount = sa.Column(sa.Float, nullable=False, server_default="0")

    status = sa.Column(
        sa.Enum("pending", "completed", "cancelled", name="order_status"),
        nullable=False,
        server_default="pending",
        comment="État de la commande",
    )

    source_system = sa.Column(
        sa.String(100),
        nullable=True,
        comment="Origine de la commande (ex: POS, WooCommerce, Deliverect, etc.)",
    )

    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())
    updated_at = sa.Column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )

    # === Relations ===
    customer = orm.relationship("Customer", back_populates="orders", lazy="joined")

    order_items = orm.relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    sales = orm.relationship(
        "Sale",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # === Méthodes utilitaires ===
    def compute_total(self):
        """Recalcule le total de la commande à partir des OrderItems."""
        self.total_amount = round(sum(item.total_price for item in self.order_items or []), 2)

    def item_count(self) -> int:
        """Retourne le nombre total d’articles dans la commande."""
        return sum(item.quantity for item in self.order_items or [])

    def average_item_price(self) -> float:
        """Retourne le prix moyen par article."""
        total_qty = self.item_count()
        return round(self.total_amount / total_qty, 2) if total_qty > 0 else 0.0

    # === Représentation ===
    def __repr__(self):
        return (
            f"<Order(id={self.id}, customer_id={self.customer_id}, "
            f"total={self.total_amount}, status='{self.status}', "
            f"source_system='{self.source_system}')>"
        )
