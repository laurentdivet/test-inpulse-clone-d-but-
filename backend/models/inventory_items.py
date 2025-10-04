"""
Modèle : InventoryItem
Représente un article en stock (matière première, emballage, etc.).
Lié à plusieurs fournisseurs via SupplierItem et à des achats (Purchase).
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class InventoryItem(Base):
    __tablename__ = "inventory_items"

    # === Colonnes ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    name = sa.Column(sa.String(255), nullable=False, unique=True, index=True)
    ean = sa.Column(sa.String(13), unique=True, nullable=True, index=True)  # Code-barres EAN-13 standard
    category = sa.Column(sa.String(100), nullable=True)
    unit = sa.Column(sa.String(50), nullable=False, server_default="unit")  # ex: g, L, pièce
    unit_price = sa.Column(sa.Float, nullable=False, server_default="0.0")
    stock_quantity = sa.Column(sa.Float, nullable=False, server_default="0.0")
    reorder_threshold = sa.Column(sa.Float, nullable=True)  # Seuil d’alerte
    updated_at = sa.Column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )

    # === Relations ===
    supplier_items = orm.relationship(
        "SupplierItem",
        back_populates="inventory_item",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    purchases = orm.relationship(
        "Purchase",
        back_populates="inventory_item",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # === Représentation ===
    def __repr__(self):
        return (
            f"<InventoryItem(id={self.id}, name='{self.name}', "
            f"unit='{self.unit}', price={self.unit_price}, stock={self.stock_quantity})>"
        )
