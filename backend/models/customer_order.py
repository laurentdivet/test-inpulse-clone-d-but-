#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
🧾 Modèle ORM : CustomerOrder – Délice’Go v14.3 FULL STABLE
------------------------------------------------------------
Commande client e-commerce (site / application).

Inclut :
 - client
 - point de retrait / magasin
 - créneau de livraison
 - items
 - gestion paiement + statut commande
 - calcul automatique du total TTC

Compatible SQLAlchemy 2.0 + MySQL 8.
============================================================
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy.sql import func, text

from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.customer import Customer
    from backend.models.store import Store
    from backend.models.delivery_slot import DeliverySlot
    from backend.models.customer_order_item import CustomerOrderItem


# Valeurs valides pour statut commande
ORDER_STATUS_VALUES = {
    "pending",
    "confirmed",
    "preparing",
    "ready",
    "delivered",
    "cancelled",
}

# Valeurs valides pour paiement
PAYMENT_STATUS_VALUES = {"pending", "paid", "refunded"}


class CustomerOrder(Base):
    __tablename__ = "customer_orders"
    __module__ = "backend.models.customer_order"

    __table_args__ = (
        sa.Index("ix_customerorder_customer", "customer_id"),
        sa.Index("ix_customerorder_store", "store_id"),
        sa.Index("ix_customerorder_slot", "delivery_slot_id"),
        sa.Index("ix_customerorder_status", "status"),
        sa.Index("ix_customerorder_created", "created_at"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
    )

    customer_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "customers.id",
            name="fk_customerorder_customer",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "stores.id",
            name="fk_customerorder_store",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
    )

    delivery_slot_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "delivery_slots.id",
            name="fk_customerorder_slot",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
    )

    total_amount: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Montant total TTC de la commande",
    )

    status: Mapped[str] = mapped_column(
        sa.Enum(*ORDER_STATUS_VALUES, name="customer_order_status_enum"),
        nullable=False,
        server_default=text("'pending'"),
    )

    payment_method: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="CB / ApplePay / Stripe / interne",
    )

    payment_status: Mapped[str] = mapped_column(
        sa.Enum(*PAYMENT_STATUS_VALUES, name="payment_status_enum"),
        nullable=False,
        server_default=text("'pending'"),
    )

    # ============================================================
    # Horodatage
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    customer: Mapped["Customer"] = relationship(
        "Customer",
        back_populates="customer_orders",
        lazy="selectin",
    )

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="customer_orders",
        lazy="selectin",
    )

    delivery_slot: Mapped["DeliverySlot | None"] = relationship(
        "DeliverySlot",
        back_populates="customer_orders",
        lazy="selectin",
    )

    items: Mapped[list["CustomerOrderItem"]] = relationship(
        "CustomerOrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # ============================================================
    # Validations
    # ============================================================

    @validates("total_amount")
    def _validate_total(self, key: str, value) -> Decimal:
        if value is None:
            return Decimal("0.00")
        if not isinstance(value, Decimal):
            value = Decimal(str(value))
        return value.quantize(Decimal("0.01"))

    @validates("status")
    def _validate_status(self, key: str, value: str) -> str:
        if value not in ORDER_STATUS_VALUES:
            raise ValueError(f"Statut commande invalide : {value}")
        return value

    @validates("payment_status")
    def _validate_payment_status(self, key: str, value: str) -> str:
        if value not in PAYMENT_STATUS_VALUES:
            raise ValueError(f"Statut paiement invalide : {value}")
        return value

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> Decimal:
        """Recalcule total_amount depuis les lignes."""
        total = sum(
            (item.compute_total() for item in (self.items or [])),
            start=Decimal("0.00")
        )
        self.total_amount = total.quantize(Decimal("0.01"))
        return self.total_amount

    def is_paid(self) -> bool:
        return self.payment_status == "paid"

    def mark_cancelled(self, reason: str | None = None) -> None:
        """Annule la commande + gère remboursement si payé."""
        self.status = "cancelled"

        if self.payment_status == "paid":
            self.payment_status = "refunded"

        if reason:
            tag = f"ANNULATION : {reason}"
            self.payment_method = (
                f"{self.payment_method} | {tag}" if self.payment_method else tag
            )

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        customer_name = None
        if self.customer:
            fn = getattr(self.customer, "first_name", "") or ""
            ln = getattr(self.customer, "last_name", "") or ""
            customer_name = f"{fn} {ln}".strip() or None

        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "customer_name": customer_name,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None)
            if self.store else None,
            "delivery_slot_id": self.delivery_slot_id,
            "status": self.status,
            "payment_method": self.payment_method,
            "payment_status": self.payment_status,
            "total_amount": float(self.total_amount or 0.0),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "items": [item.as_dict() for item in self.items],
        }

    # ============================================================
    # Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<CustomerOrder(id={self.id}, customer_id={self.customer_id}, "
            f"status='{self.status}', payment_status='{self.payment_status}', "
            f"total={self.total_amount})>"
        )
