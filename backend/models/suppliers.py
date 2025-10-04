"""
Modèle : Supplier
Représente un fournisseur (ex : Maraîcher Paris, Boucherie Rungis...).
Chaque fournisseur peut fournir plusieurs ingrédients, items, commandes et achats.
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    # === Colonnes principales ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    name = sa.Column(sa.String(255), nullable=False, unique=True, index=True)
    email = sa.Column(sa.String(255), nullable=True)
    phone = sa.Column(sa.String(50), nullable=True)
    address = sa.Column(sa.String(255), nullable=True)
    city = sa.Column(sa.String(100), nullable=True)
    country = sa.Column(sa.String(100), nullable=False, server_default="France")
    is_active = sa.Column(
        sa.Boolean().with_variant(mysql.TINYINT(1), "mysql"),
        nullable=False,
        server_default=sa.text("1"),
    )

    created_at = sa.Column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
    )
    updated_at = sa.Column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        nullable=False,
    )

    # === Relations ===
    ingredients = orm.relationship(
        "Ingredient",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    purchases = orm.relationship(
        "Purchase",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    supplier_orders = orm.relationship(
        "SupplierOrder",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    supplier_items = orm.relationship(
        "SupplierItem",
        back_populates="supplier",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # === Méthodes utilitaires ===
    def __repr__(self):
        return (
            f"<Supplier(id={self.id}, name='{self.name}', email='{self.email}', "
            f"phone='{self.phone}', city='{self.city}', active={self.is_active})>"
        )

    def full_address(self):
        """Retourne l'adresse complète du fournisseur."""
        return ", ".join(
            [p for p in [self.address, self.city, self.country] if p]
        )
