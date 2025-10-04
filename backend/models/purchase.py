"""
Modèle : Purchase
Représente un achat réel effectué auprès d’un fournisseur.
Chaque achat est lié à un fournisseur et, le cas échéant, à un article d’inventaire.
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class Purchase(Base):
    __tablename__ = "purchases"

    # === Colonnes principales ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    supplier_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
    )

    inventory_item_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("inventory_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
    )

    quantity = sa.Column(sa.Float, nullable=False, server_default="0")
    unit_price = sa.Column(sa.Float, nullable=False, server_default="0")
    total_amount = sa.Column(sa.Float, nullable=False, server_default="0")

    currency = sa.Column(sa.String(10), nullable=False, server_default="EUR")
    status = sa.Column(
        sa.Enum("pending", "received", "cancelled", name="purchase_status"),
        nullable=False,
        server_default="received",
    )

    purchase_date = sa.Column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        index=True,
    )

    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp(), nullable=False)
    updated_at = sa.Column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        nullable=False,
    )

    # === Relations ===
    supplier = orm.relationship(
        "Supplier",
        back_populates="purchases",
        lazy="joined",
    )

    inventory_item = orm.relationship(
        "InventoryItem",
        back_populates="purchases",
        lazy="joined",
    )

    # === Méthodes utilitaires ===
    def compute_total(self):
        """Recalcule le montant total de l’achat."""
        self.total_amount = round((self.quantity or 0.0) * (self.unit_price or 0.0), 2)

    def as_dict(self):
        """Retourne un dictionnaire simplifié (utile pour API / dashboard)."""
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "inventory_item_id": self.inventory_item_id,
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "total_amount": self.total_amount,
            "currency": self.currency,
            "status": self.status,
            "purchase_date": self.purchase_date,
        }

    # === Représentation ===
    def __repr__(self):
        return (
            f"<Purchase(id={self.id}, supplier_id={self.supplier_id}, "
            f"item_id={self.inventory_item_id}, qty={self.quantity}, "
            f"unit_price={self.unit_price}, total={self.total_amount}, status='{self.status}')>"
        )
