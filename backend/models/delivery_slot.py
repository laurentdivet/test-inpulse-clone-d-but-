#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : DeliverySlot (Délice’Go v14.x — FULL STABLE)
------------------------------------------------------------
Créneau de livraison pour les commandes clients.

Caractéristiques :
 - date + heure de début + fin
 - limite max_orders
 - disponibilité dynamique
 - lien avec un store (optionnel)
 - lien avec CustomerOrder
============================================================
"""

from __future__ import annotations

from datetime import date, time, datetime

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

# Base ORM unique
from backend.core.database import Base


class DeliverySlot(Base):
    """
    Représente un créneau de livraison disponible pour les commandes clients.
    """

    __tablename__ = "delivery_slots"
    __module__ = "backend.models.delivery_slot"

    __table_args__ = (
        sa.UniqueConstraint(
            "date", "start_time", "store_id",
            name="uq_deliveryslot_unique"
        ),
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
    # Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du créneau"
    )

    date: Mapped[date] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date du créneau"
    )

    start_time: Mapped[time] = mapped_column(
        sa.Time,
        nullable=False,
        comment="Heure de début"
    )

    end_time: Mapped[time] = mapped_column(
        sa.Time,
        nullable=False,
        comment="Heure de fin"
    )

    max_orders: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("10"),
        comment="Nombre maximum de commandes acceptées"
    )

    available: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="1 = disponible, 0 = complet"
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Magasin associé (facultatif)"
    )

    # ============================================================
    # Horodatages
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp()
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP")
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="delivery_slots",
        lazy="selectin"
    )

    customer_orders: Mapped[list["CustomerOrder"]] = relationship(
        "CustomerOrder",
        back_populates="delivery_slot",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin"
    )

    # ============================================================
    # Validations métier
    # ============================================================

    @validates("start_time", "end_time")
    def _validate_times(self, key: str, value: time) -> time:
        """Validation stricte : start_time < end_time."""
        if key == "end_time" and value and getattr(self, "start_time", None):
            if value <= self.start_time:
                raise ValueError("end_time doit être strictement après start_time")

        if key == "start_time" and value and getattr(self, "end_time", None):
            if self.end_time <= value:
                raise ValueError("end_time doit être strictement après start_time")

        return value

    @validates("max_orders")
    def _validate_max_orders(self, key: str, value: int) -> int:
        if value is None or int(value) < 0:
            raise ValueError("max_orders doit être >= 0")
        return int(value)

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def remaining_capacity(self) -> int:
        """Nombre de commandes pouvant encore être acceptées."""
        current = len(self.customer_orders or [])
        return max(self.max_orders - current, 0)

    def is_full(self) -> bool:
        """Retourne True si le créneau est plein."""
        return self.remaining_capacity() <= 0

    def update_availability(self) -> None:
        """Met automatiquement à jour available en fonction du remplissage."""
        self.available = not self.is_full()

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "date": self.date.isoformat(),
            "start_time": self.start_time.strftime("%H:%M"),
            "end_time": self.end_time.strftime("%H:%M"),
            "max_orders": self.max_orders,
            "available": bool(self.available),
            "remaining_capacity": self.remaining_capacity(),
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    # ============================================================
    # Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<DeliverySlot(id={self.id}, date={self.date}, "
            f"start={self.start_time}, end={self.end_time}, "
            f"available={self.available}, max_orders={self.max_orders}, "
            f"store_id={self.store_id})>"
        )
