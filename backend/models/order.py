#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : Order (Délice'Go v14.x FINAL — SQLAlchemy 2.0)
------------------------------------------------------------
Commandes internes (magasin / laboratoire).
Distinct du CustomerOrder (e-commerce).
============================================================
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

# Base ORM unique
from backend.core.database import Base


# États autorisés
ORDER_STATUS_VALUES = ("pending", "completed", "cancelled")


class Order(Base):
    """Commande interne d’un magasin ou laboratoire."""

    __tablename__ = "orders"
    __module__ = "backend.models.order"

    __table_args__ = (
        sa.CheckConstraint(
            "status IN ('pending', 'completed', 'cancelled')",
            name="ck_orders_status_values",
        ),
        sa.Index("ix_orders_status", "status"),
        sa.Index("ix_orders_store_id", "store_id"),
        sa.Index("ix_orders_customer_id", "customer_id"),
        sa.Index("ix_orders_order_date", "order_date"),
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

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Magasin ou laboratoire émetteur",
    )

    customer_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("customers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Client interne (optionnel)",
    )

    total_amount: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Montant total TTC",
    )

    status: Mapped[str] = mapped_column(
        sa.Enum(*ORDER_STATUS_VALUES, name="order_status_enum"),
        nullable=False,
        server_default="pending",
        comment="Statut de la commande",
    )

    source_system: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Origine (ERP, API, manuel...)",
    )

    order_date: Mapped[datetime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la commande",
    )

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

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="orders",
        lazy="selectin",
    )

    customer: Mapped["Customer | None"] = relationship(
        "Customer",
        back_populates="orders",
        lazy="selectin",
    )

    order_items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    sales: Mapped[list["Sale"]] = relationship(
        "Sale",
        back_populates="order",
        lazy="selectin",
    )

    # ============================================================
    # Validations
    # ============================================================

    @validates("total_amount")
    def _validate_total_amount(self, key: str, value) -> Decimal:
        if value is None:
            return Decimal("0.00")
        if not isinstance(value, Decimal):
            value = Decimal(str(value))
        return value.quantize(Decimal("0.01"))

    @validates("status")
    def _validate_status(self, key: str, value: str) -> str:
        if value not in ORDER_STATUS_VALUES:
            raise ValueError(f"Statut invalide : '{value}'")
        return value

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> Decimal:
        """Recalcule le montant total à partir des order_items."""
        total = sum(
            (item.total_price or Decimal("0.00"))
            for item in self.order_items
        )
        self.total_amount = total.quantize(Decimal("0.01"))
        return self.total_amount

    def item_count(self) -> int:
        return sum((item.quantity or 0) for item in self.order_items)

    def average_item_price(self) -> float:
        count = self.item_count()
        return float(self.total_amount) / count if count else 0.0

    def mark_completed(self) -> None:
        self.status = "completed"

    def cancel(self, reason: str | None = None) -> None:
        self.status = "cancelled"
        if reason:
            origin = self.source_system or "manual"
            self.source_system = f"{origin} | ANNULATION : {reason}"

    # ============================================================
    # JSON
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "customer_id": self.customer_id,
            "customer_name": getattr(self.customer, "name", None),
            "total_amount": float(self.total_amount),
            "status": self.status,
            "source_system": self.source_system,
            "order_date": self.order_date.isoformat(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "item_count": self.item_count(),
            "average_item_price": self.average_item_price(),
        }

    # ============================================================
    # Représentation
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<Order(id={self.id}, store_id={self.store_id}, "
            f"customer_id={self.customer_id}, total={self.total_amount}, "
            f"status='{self.status}')>"
        )
