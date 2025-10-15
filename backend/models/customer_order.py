#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : CustomerOrder (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Lie un client à un créneau de livraison et regroupe les
CustomerOrderItems correspondants.

🔗 Liens :
 - Customer → client rattaché (obligatoire)
 - Store → point de retrait ou préparation (nullable)
 - DeliverySlot → créneau de livraison (nullable)
 - CustomerOrderItem → détails des produits commandés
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


class CustomerOrder(Base):
    """
    Table : customer_orders
    -----------------------
    Représente une commande client passée via le site ou l’application.
    """

    __tablename__ = "customer_orders"
    __module__ = "backend.models.customer_order"

    __table_args__ = (
        # Index & perfs
        sa.Index("ix_customer_orders_customer_id", "customer_id"),
        sa.Index("ix_customer_orders_store_id", "store_id"),
        sa.Index("ix_customer_orders_delivery_slot_id", "delivery_slot_id"),
        sa.Index("ix_customer_orders_status", "status"),
        sa.Index("ix_customer_orders_created_at", "created_at"),
        # MySQL options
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
        comment="Identifiant unique de la commande client",
    )

    customer_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("customers.id", name="fk_customer_orders_customer", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Référence vers le client ayant passé la commande",
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", name="fk_customer_orders_store", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Point de vente (magasin ou labo) rattaché à la commande",
    )

    delivery_slot_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("delivery_slots.id", name="fk_customer_orders_slot", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Créneau de livraison associé à la commande (facultatif)",
    )

    # Montant TTC : utiliser DECIMAL (Numeric) pour éviter les erreurs flottantes
    total_amount: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Montant total TTC de la commande (€)",
    )

    status: Mapped[str] = mapped_column(
        sa.Enum(
            "pending",
            "confirmed",
            "preparing",
            "ready",
            "delivered",
            "cancelled",
            name="customer_order_status_enum",
        ),
        nullable=False,
        server_default=text("'pending'"),
        comment="Statut de la commande e-commerce",
    )

    payment_method: Mapped[str | None] = mapped_column(
        sa.String(50),
        nullable=True,
        comment="Méthode de paiement utilisée (CB, espèces, etc.)",
    )

    payment_status: Mapped[str | None] = mapped_column(
        sa.Enum("pending", "paid", "refunded", name="payment_status_enum"),
        nullable=True,
        server_default=text("'pending'"),
        comment="Statut du paiement client",
    )

    # ============================================================
    # 🕓 Horodatages (MySQL : timezone=False + CURRENT_TIMESTAMP)
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la commande",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour de la commande",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    customer: Mapped["Customer"] = relationship(
        "Customer",
        back_populates="customer_orders",
        lazy="selectin",
        passive_deletes=True,   # cohérent avec ondelete=CASCADE
        doc="Client ayant passé la commande.",
    )

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="customer_orders",
        lazy="selectin",
        passive_deletes=True,   # cohérent avec ondelete=SET NULL
        doc="Magasin ou laboratoire associé à la commande.",
    )

    delivery_slot: Mapped["DeliverySlot | None"] = relationship(
        "DeliverySlot",
        back_populates="customer_orders",
        lazy="selectin",
        passive_deletes=True,   # cohérent avec ondelete=SET NULL (v10.3)
        doc="Créneau de livraison sélectionné par le client.",
    )

    items: Mapped[list["CustomerOrderItem"]] = relationship(
        "CustomerOrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Liste des produits ou menus contenus dans la commande.",
    )

    # ============================================================
    # ✅ Validations simples
    # ============================================================

    @validates("total_amount")
    def _validate_total_amount(self, key: str, value) -> Decimal:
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
        allowed = {"pending", "confirmed", "preparing", "ready", "delivered", "cancelled"}
        if value not in allowed:
            raise ValueError(f"Status invalide: {value}")
        return value

    @validates("payment_status")
    def _validate_payment_status(self, key: str, value: str | None) -> str | None:
        if value is None:
            return value
        allowed = {"pending", "paid", "refunded"}
        if value not in allowed:
            raise ValueError(f"Payment status invalide: {value}")
        return value

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> Decimal:
        """
        Recalcule le total TTC de la commande à partir des CustomerOrderItems.
        Préfère Decimal pour éviter les imprécisions binaires.
        """
        try:
            total = sum(
                (item.compute_total() for item in (self.items or [])),
                start=Decimal("0.00"),
            )
            # Normalise à 2 décimales
            self.total_amount = (total or Decimal("0.00")).quantize(Decimal("0.01"))
        except Exception:
            self.total_amount = Decimal("0.00")
        return self.total_amount

    def is_paid(self) -> bool:
        """Retourne True si la commande est payée."""
        return self.payment_status == "paid"

    def mark_cancelled(self, reason: str | None = None) -> None:
        """Annule la commande avec raison optionnelle (et marque payé→remboursé)."""
        self.status = "cancelled"
        if self.payment_status == "paid":
            self.payment_status = "refunded"
        if reason:
            # On annote la méthode de paiement pour traçabilité légère
            base = self.payment_method or ""
            suffix = f" | Annulée : {reason}"
            self.payment_method = f"{base}{suffix}" if suffix not in base else base

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une représentation JSON complète pour l’API publique."""
        return {
            "id": self.id,
            "customer_id": self.customer_id,
            "customer_name": getattr(self.customer, "name", None) if self.customer else None,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None) if self.store else None,
            "delivery_slot_id": self.delivery_slot_id,
            "status": self.status,
            "payment_method": self.payment_method,
            "payment_status": self.payment_status,
            "total_amount": float(self.total_amount or Decimal("0.00")),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "items": [item.as_dict() for item in self.items] if self.items else [],
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<CustomerOrder(id={self.id}, customer_id={self.customer_id}, "
            f"store_id={self.store_id}, status='{self.status}', "
            f"payment_status='{self.payment_status}', total={self.total_amount})>"
        )
