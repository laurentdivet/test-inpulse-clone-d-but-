"""
Modèle : SupplierItem
Associe un fournisseur à un article d'inventaire (InventoryItem) avec un tarif d'achat.
Permet de gérer plusieurs tarifs fournisseurs pour un même produit.
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class SupplierItem(Base):
    __tablename__ = "supplier_items"

    # === Colonnes principales ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    supplier_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )

    inventory_item_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("inventory_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
    )

    order_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("supplier_orders.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
    )

    price = sa.Column(sa.Float, nullable=False, server_default="0.0")
    currency = sa.Column(sa.String(10), nullable=False, server_default="EUR")
    quantity = sa.Column(sa.Float, nullable=True)
    total_cost = sa.Column(sa.Float, nullable=True)

    last_updated = sa.Column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )

    # === Relations ===
    supplier = orm.relationship("Supplier", back_populates="supplier_items", lazy="joined")
    inventory_item = orm.relationship("InventoryItem", back_populates="supplier_items", lazy="joined")
    order = orm.relationship("SupplierOrder", back_populates="items", lazy="joined")

    # === Méthodes utilitaires ===
    def compute_total_cost(self):
        """Calcule le coût total de la ligne (prix × quantité)."""
        if self.quantity and self.price:
            self.total_cost = round(self.price * self.quantity, 2)
        else:
            self.total_cost = 0.0

    def as_dict(self):
        """Retourne les infos de la ligne pour usage API / dashboard."""
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "inventory_item_id": self.inventory_item_id,
            "order_id": self.order_id,
            "price": self.price,
            "quantity": self.quantity,
            "total_cost": self.total_cost,
            "currency": self.currency,
            "last_updated": self.last_updated,
        }

    def __repr__(self):
        return (
            f"<SupplierItem(id={self.id}, supplier_id={self.supplier_id}, "
            f"inventory_item_id={self.inventory_item_id}, price={self.price}, "
            f"quantity={self.quantity}, total_cost={self.total_cost}, "
            f"currency='{self.currency}')>"
        )
