"""
Modèle : Customer
Représente un client (particulier ou professionnel).
Permet d’historiser ses commandes et de calculer ses statistiques.
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class Customer(Base):
    __tablename__ = "customers"

    # === Colonnes principales ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    name = sa.Column(sa.String(255), nullable=False, index=True)
    email = sa.Column(sa.String(255), unique=True, nullable=True, index=True)
    phone = sa.Column(sa.String(50), nullable=True)
    city = sa.Column(sa.String(100), nullable=True)
    country = sa.Column(sa.String(100), nullable=True, server_default="France")

    is_active = sa.Column(sa.Boolean, nullable=False, server_default=sa.text("1"))
    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())
    updated_at = sa.Column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )

    # === Relations ===
    orders = orm.relationship(
        "Order",
        back_populates="customer",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # === Méthodes utilitaires ===
    def total_spent(self) -> float:
        """Retourne le total dépensé par le client sur toutes ses commandes."""
        if not self.orders:
            return 0.0
        return round(sum(order.total_amount or 0 for order in self.orders), 2)

    def last_order_date(self):
        """Retourne la date de la dernière commande (ou None)."""
        if not self.orders:
            return None
        return max((order.created_at for order in self.orders if order.created_at), default=None)

    def as_dict(self):
        """Retourne une représentation simple pour API ou dashboard."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "city": self.city,
            "country": self.country,
            "total_spent": self.total_spent(),
            "last_order_date": self.last_order_date(),
        }

    # === Représentation ===
    def __repr__(self):
        return (
            f"<Customer(id={self.id}, name='{self.name}', email='{self.email}', "
            f"city='{self.city}', active={self.is_active})>"
        )
