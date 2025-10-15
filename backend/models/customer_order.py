#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : CustomerOrder (Commandes clients)
------------------------------------------------------------
Lie un client à un créneau de livraison et regroupe les
CustomerOrderItems correspondants.
============================================================
"""

from __future__ import annotations
from datetime import datetime
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class CustomerOrder(Base):
    __tablename__ = "customer_orders"
    __table_args__ = (
        sa.ForeignKeyConstraint(
            ["customer_id"], ["customers.id"],
            name="fk_customer_orders_customer",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["delivery_slot_id"], ["delivery_slots.id"],
            name="fk_customer_orders_slot",
            ondelete="SET NULL",
        ),
        sa.Index("ix_customerorder_status", "status"),
        sa.Index("ix_customerorder_customer_id", "customer_id"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la commande client",
    )

    customer_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        nullable=False,
        comment="Référence vers le client ayant passé la commande",
    )

    delivery_slot_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        nullable=True,
        comment="Créneau de livraison associé à la commande (facultatif)",
    )

    total_amount: Mapped[float] = mapped_column(
        mysql.FLOAT(unsigned=True),
        nullable=False,
        server_default=text("0.0"),
        comment="Montant total TTC de la commande",
    )

    status: Mapped[str] = mapped_column(
        sa.Enum("pending", "confirmed", "delivered", "cancelled", name="order_status"),
        nullable=False,
        server_default=text("'pending'"),
        comment="Statut de la commande (enum MySQL réel)",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la commande",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour de la commande",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    customer: Mapped["Customer"] = relationship(
        "Customer",
        back_populates="customer_orders",  # ✅ corrigé (avant : orders)
        lazy="selectin",
        doc="Client ayant passé la commande (API publique).",
    )

    delivery_slot: Mapped["DeliverySlot"] = relationship(
        "DeliverySlot",
        back_populates="customer_orders",  # ✅ corrigé pour cohérence
        lazy="selectin",
    )

    items: Mapped[list["CustomerOrderItem"]] = relationship(
        "CustomerOrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def compute_total(self) -> float:
        if not self.items:
            return 0.0
        return round(sum(i.compute_total() for i in self.items), 2)

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "delivery_slot_id": self.delivery_slot_id,
            "status": self.status,
            "total_amount": float(self.total_amount or 0.0),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "items": [item.as_dict() for item in self.items] if self.items else [],
        }

    def __repr__(self) -> str:
        return (
            f"<CustomerOrder(id={self.id}, customer_id={self.customer_id}, "
            f"status='{self.status}', total={self.total_amount})>"
        )
