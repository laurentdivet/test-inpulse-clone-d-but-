"""
Modèle : SupplierOrder
----------------------------------------
Représente une commande passée à un fournisseur.
Utilisée pour générer les bons de commande PDF, suivre les statuts et les réceptions.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class SupplierOrder(Base):
    __tablename__ = "supplier_orders"

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la commande fournisseur",
    )

    supplier_id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Fournisseur concerné par la commande",
    )

    order_reference: Mapped[str | None] = mapped_column(
        sa.String(100),
        unique=True,
        nullable=True,
        comment="Référence interne ou externe unique de la commande (ex: PO-2025-001)",
    )

    notes: Mapped[str | None] = mapped_column(
        sa.Text,
        nullable=True,
        comment="Notes ou commentaires internes relatifs à la commande",
    )

    total_amount: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default="0.0",
        comment="Montant total de la commande (€)",
    )

    currency: Mapped[str] = mapped_column(
        sa.String(10),
        nullable=False,
        server_default="EUR",
        comment="Devise utilisée pour la commande",
    )

    status: Mapped[str] = mapped_column(
        sa.Enum("pending", "sent", "received", "cancelled", name="supplier_order_status"),
        nullable=False,
        server_default="pending",
        index=True,
        comment="Statut actuel de la commande fournisseur",
    )

    order_date: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d’émission de la commande",
    )

    received_date: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime,
        nullable=True,
        comment="Date de réception effective (si applicable)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création de la commande",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        comment="Horodatage de dernière mise à jour de la commande",
    )

    # === Relations ORM ===
    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="supplier_orders",
        lazy="joined",
        doc="Fournisseur lié à cette commande.",
    )

    items: Mapped[list["SupplierItem"]] = relationship(
        "SupplierItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lignes d’articles (SupplierItem) associées à la commande.",
    )

    # === Méthodes utilitaires ===
    def compute_total(self) -> float:
        """Recalcule le total de la commande à partir des items liés."""
        try:
            if not self.items:
                self.total_amount = 0.0
            else:
                self.total_amount = round(
                    sum(float(item.total_cost or 0.0) for item in self.items), 2
                )
        except Exception:
            self.total_amount = 0.0
        return self.total_amount

    def mark_sent(self):
        """Marque la commande comme envoyée au fournisseur."""
        self.status = "sent"

    def mark_received(self):
        """Marque la commande comme reçue et enregistre la date de réception."""
        self.status = "received"
        self.received_date = func.now()

    def cancel(self, reason: str | None = None):
        """Annule la commande (optionnellement avec une note)."""
        self.status = "cancelled"
        if reason:
            self.notes = (self.notes or "") + f"\n[ANNULATION] {reason}"

    def is_received(self) -> bool:
        """Renvoie True si la commande est marquée comme reçue."""
        return self.status == "received"

    def as_dict(self) -> dict:
        """Retourne une représentation simplifiée (utile pour API / dashboard)."""
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None),
            "order_reference": self.order_reference,
            "status": self.status,
            "total_amount": self.total_amount,
            "currency": self.currency,
            "order_date": self.order_date.isoformat() if self.order_date else None,
            "received_date": self.received_date.isoformat() if self.received_date else None,
            "notes": self.notes,
        }

    # === Représentation ===
    def __repr__(self) -> str:
        return (
            f"<SupplierOrder(id={self.id}, supplier_id={self.supplier_id}, "
            f"status='{self.status}', total={self.total_amount}, "
            f"currency='{self.currency}', order_date={self.order_date})>"
        )
