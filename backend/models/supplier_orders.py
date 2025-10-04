"""
Modèle : SupplierOrder
Représente une commande passée à un fournisseur.
Utilisée pour générer les bons de commande PDF et suivre la réception.
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class SupplierOrder(Base):
    __tablename__ = "supplier_orders"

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

    order_reference = sa.Column(sa.String(100), unique=True, nullable=True)
    notes = sa.Column(sa.Text, nullable=True)

    total_amount = sa.Column(sa.Float, nullable=False, server_default="0")
    currency = sa.Column(sa.String(10), nullable=False, server_default="EUR")

    status = sa.Column(
        sa.Enum("pending", "sent", "received", "cancelled", name="supplier_order_status"),
        nullable=False,
        server_default="pending",
        index=True,
    )

    order_date = sa.Column(sa.DateTime, server_default=func.current_timestamp(), nullable=False)
    received_date = sa.Column(sa.DateTime, nullable=True)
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
        back_populates="supplier_orders",
        lazy="joined",
    )

    # Lignes de commande (SupplierItem)
    items = orm.relationship(
        "SupplierItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # === Méthodes utilitaires ===
    def compute_total(self):
        """Recalcule le total de la commande à partir des items liés."""
        if self.items:
            self.total_amount = sum(item.total_cost for item in self.items if item.total_cost)

    def mark_received(self):
        """Marque la commande comme reçue."""
        self.status = "received"
        self.received_date = func.now()

    def is_received(self) -> bool:
        """Renvoie True si la commande est reçue."""
        return self.status == "received"

    def as_dict(self):
        """Retourne un dictionnaire pour usage API / dashboard."""
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "order_reference": self.order_reference,
            "status": self.status,
            "total_amount": self.total_amount,
            "currency": self.currency,
            "order_date": self.order_date,
            "received_date": self.received_date,
        }

    # === Représentation ===
    def __repr__(self):
        return (
            f"<SupplierOrder(id={self.id}, supplier_id={self.supplier_id}, "
            f"status='{self.status}', total_amount={self.total_amount}, "
            f"order_date={self.order_date}, currency='{self.currency}')>"
        )
