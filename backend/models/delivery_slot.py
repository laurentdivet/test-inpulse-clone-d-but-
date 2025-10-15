#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : DeliverySlot (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Représente un créneau de livraison pour les commandes clients.

Chaque créneau :
 - est défini par une date, une heure de début et de fin
 - limite le nombre de commandes (max_orders)
 - peut être associé à un store spécifique (store_id nullable)
 - est lié à plusieurs CustomerOrder

Relations :
 - CustomerOrder (back_populates = delivery_slot)
 - Store         (back_populates = delivery_slots)
============================================================
"""

from __future__ import annotations
from datetime import date, time, datetime
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from backend.db import Base


class DeliverySlot(Base):
    """
    Table : delivery_slots
    ----------------------
    Définit les créneaux de livraison disponibles pour les clients.
    """

    __tablename__ = "delivery_slots"
    __module__ = "backend.models.delivery_slot"

    __table_args__ = (
        sa.UniqueConstraint("date", "start_time", "store_id", name="uq_deliveryslot_unique"),
        sa.Index("ix_deliveryslot_date", "date"),
        sa.Index("ix_deliveryslot_available", "available"),
        sa.Index("ix_deliveryslot_store_id", "store_id"),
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
        comment="Identifiant unique du créneau de livraison",
    )

    date: Mapped[date] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date du créneau de livraison",
    )

    start_time: Mapped[time] = mapped_column(
        sa.Time,
        nullable=False,
        comment="Heure de début du créneau",
    )

    end_time: Mapped[time] = mapped_column(
        sa.Time,
        nullable=False,
        comment="Heure de fin du créneau",
    )

    max_orders: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("10"),
        comment="Nombre maximum de commandes pour ce créneau",
    )

    available: Mapped[bool] = mapped_column(
        sa.Boolean,
        nullable=False,
        server_default=text("1"),
        comment="True si le créneau accepte encore des commandes",
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Magasin ou laboratoire associé au créneau",
    )

    # ============================================================
    # 🕓 Métadonnées
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création du créneau de livraison",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour du créneau de livraison",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="delivery_slots",
        lazy="selectin",
        doc="Magasin ou laboratoire associé au créneau de livraison.",
    )

    customer_orders: Mapped[list["CustomerOrder"]] = relationship(
        "CustomerOrder",
        back_populates="delivery_slot",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Commandes clients liées à ce créneau de livraison.",
    )

    # ============================================================
    # ✅ Validations métier
    # ============================================================

    @validates("end_time", "start_time")
    def _validate_times(self, key: str, value: time) -> time:
        """Assure que end_time > start_time (sauf si traversée minuit)."""
        if key == "end_time" and value and self.start_time:
            if value <= self.start_time:
                raise ValueError("end_time doit être strictement après start_time")
        if key == "start_time" and value and self.end_time:
            if self.end_time <= value:
                raise ValueError("end_time doit être strictement après start_time")
        return value

    @validates("max_orders")
    def _validate_max_orders(self, key: str, value: int) -> int:
        if value is None or value < 0:
            raise ValueError("max_orders doit être >= 0")
        return value

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def remaining_capacity(self) -> int:
        """Retourne le nombre de places restantes pour ce créneau."""
        current_orders = len(self.customer_orders or [])
        return max(self.max_orders - current_orders, 0)

    def is_full(self) -> bool:
        """Indique si le créneau est complet."""
        return self.remaining_capacity() <= 0

    def update_availability(self) -> None:
        """Met à jour la disponibilité en fonction du remplissage."""
        self.available = not self.is_full()

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une représentation JSON pour l’API publique."""
        return {
            "id": self.id,
            "date": self.date.isoformat() if self.date else None,
            "start_time": self.start_time.strftime("%H:%M") if self.start_time else None,
            "end_time": self.end_time.strftime("%H:%M") if self.end_time else None,
            "max_orders": self.max_orders,
            "available": bool(self.available),
            "remaining_capacity": self.remaining_capacity(),
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None) if self.store else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<DeliverySlot(id={self.id}, date={self.date}, "
            f"start={self.start_time}, end={self.end_time}, "
            f"available={self.available}, max_orders={self.max_orders}, "
            f"store_id={self.store_id})>"
        )
