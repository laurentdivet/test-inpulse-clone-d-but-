#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : Order (Délice'Go v11.0 Stable ✅)
------------------------------------------------------------
Représente une commande client INTERNE (magasin/laboratoire),
distincte des commandes e-commerce (CustomerOrder).

🔗 Relations principales :
 - Store → point de vente rattaché (nullable)
 - Customer → client ayant passé la commande (nullable)
 - OrderItem → détails des produits commandés
 - Sale → ventes associées à cette commande

⚠️ Différence avec CustomerOrder :
 - Order = commandes internes (POS, labo, back-office)
 - CustomerOrder = commandes e-commerce (frontend public)
============================================================
"""

from __future__ import annotations
from datetime import datetime
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from backend.db import Base

# ============================================================
# ⚙️ Constantes globales
# ============================================================
ORDER_STATUS_VALUES = ("pending", "completed", "cancelled")


class Order(Base):
    """
    Table : orders
    --------------
    Représente une commande interne (magasin/labo).
    Liée à un Store et un Customer, contenant plusieurs OrderItems.
    """

    __tablename__ = "orders"
    __module__ = "backend.models.order"

    __table_args__ = (
        # Contraintes
        sa.CheckConstraint(
            f"status IN {ORDER_STATUS_VALUES}",
            name="ck_orders_status_values",
        ),
        # Index optimisés
        sa.Index("ix_orders_status", "status"),
        sa.Index("ix_orders_store_id", "store_id"),
        sa.Index("ix_orders_customer_id", "customer_id"),
        sa.Index("ix_orders_order_date", "order_date"),
        # MySQL config
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la commande interne",
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "stores.id",
            name="fk_orders_store",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Point de vente associé à la commande",
    )

    customer_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "customers.id",
            name="fk_orders_customer",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Client ayant passé la commande (NULL si commande anonyme)",
    )

    total_amount: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Montant total TTC de la commande (€)",
    )

    status: Mapped[str] = mapped_column(
        sa.Enum(*ORDER_STATUS_VALUES, name="order_status_enum"),
        nullable=False,
        server_default=text("'pending'"),
        comment="Statut de la commande (pending, completed, cancelled)",
    )

    source_system: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Origine du système (POS, labo, back-office, API, etc.)",
    )

    order_date: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date et heure de création de la commande",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de l'enregistrement en base",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="orders",
        lazy="selectin",
        passive_deletes=True,
        doc="Magasin ou laboratoire associé à cette commande interne.",
    )

    customer: Mapped["Customer | None"] = relationship(
        "Customer",
        back_populates="orders",
        lazy="selectin",
        passive_deletes=True,
        doc="Client ayant passé la commande (cohérent avec Customer.orders).",
    )

    order_items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lignes détaillant les produits inclus dans la commande interne.",
    )

    sales: Mapped[list["Sale"]] = relationship(
        "Sale",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Historique des ventes issues de cette commande.",
    )

    # ============================================================
    # ✅ Validations
    # ============================================================

    @validates("total_amount")
    def _validate_total_amount(self, key: str, value) -> Decimal:
        """Force le total en Decimal avec 2 décimales exactes."""
        if value is None:
            return Decimal("0.00")
        if isinstance(value, float):
            value = Decimal(str(value))
        if isinstance(value, int):
            value = Decimal(value)
        if not isinstance(value, Decimal):
            value = Decimal(str(value))
        return value.quantize(Decimal("0.01"))

    @validates("status")
    def _validate_status(self, key: str, value: str) -> str:
        """Valide que le statut est dans la liste autorisée."""
        if value not in ORDER_STATUS_VALUES:
            raise ValueError(f"❌ Statut invalide : {value}")
        return value

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> Decimal:
        """Recalcule le total TTC à partir des OrderItems."""
        try:
            total = sum(
                (item.total_price or Decimal("0.00")) for item in (self.order_items or [])
            )
            self.total_amount = total.quantize(Decimal("0.01"))
        except Exception:
            self.total_amount = Decimal("0.00")
        return self.total_amount

    def item_count(self) -> int:
        """Retourne le nombre total d'articles commandés."""
        try:
            return int(sum((item.quantity or 0) for item in (self.order_items or [])))
        except Exception:
            return 0

    def average_item_price(self) -> float:
        """Retourne le prix moyen par article."""
        qty = self.item_count()
        return round(float(self.total_amount) / qty, 2) if qty > 0 else 0.0

    def mark_completed(self) -> None:
        """Marque la commande comme terminée."""
        self.status = "completed"

    def cancel(self, reason: str | None = None) -> None:
        """Annule la commande avec une raison optionnelle."""
        self.status = "cancelled"
        if reason:
            note = f"[ANNULATION] {reason}"
            base = self.source_system or "manual"
            self.source_system = f"{base} | {note}" if note not in base else base

    def is_completed(self) -> bool:
        """Retourne True si la commande est terminée."""
        return self.status == "completed"

    def is_cancelled(self) -> bool:
        """Retourne True si la commande est annulée."""
        return self.status == "cancelled"

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une représentation JSON pour API / dashboard."""
        return {
            "id": self.id,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None) if self.store else None,
            "customer_id": self.customer_id,
            "customer_name": getattr(self.customer, "name", None) if self.customer else None,
            "total_amount": float(self.total_amount or 0.0),
            "status": self.status,
            "source_system": self.source_system,
            "order_date": self.order_date.isoformat() if self.order_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "item_count": self.item_count(),
            "average_item_price": self.average_item_price(),
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<Order(id={self.id}, store_id={self.store_id}, "
            f"customer_id={self.customer_id}, total={self.total_amount}, "
            f"status='{self.status}', source='{self.source_system}', "
            f"order_date={self.order_date})>"
        )
