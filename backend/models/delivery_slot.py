#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : DeliverySlot (harmonisé DB + ORM stable)
------------------------------------------------------------
Représente un créneau de livraison pour les commandes clients.

Chaque créneau :
 - est défini par une date, une heure de début et de fin
 - limite le nombre de commandes (max_orders)
 - est lié à plusieurs CustomerOrder

Relations :
 - CustomerOrder (back_populates = delivery_slot)
============================================================
"""

from __future__ import annotations
from datetime import date, time
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import text
from sqlalchemy.orm import Mapped, mapped_column, relationship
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
        sa.Index("ix_deliveryslot_date", "date"),
        sa.Index("ix_deliveryslot_available", "available"),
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
        sa.Boolean(create_constraint=False).with_variant(mysql.TINYINT(1), "mysql"),
        nullable=False,
        server_default=text("1"),
        comment="Indique si le créneau est disponible (1) ou complet (0)",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    customer_orders: Mapped[list["CustomerOrder"]] = relationship(
        "CustomerOrder",
        back_populates="delivery_slot",  # ✅ cohérent avec CustomerOrder
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Commandes client associées à ce créneau de livraison.",
    )

    # ============================================================
    # 🧮 Méthodes utilitaires
    # ============================================================

    def remaining_capacity(self) -> int:
        """Retourne le nombre de places restantes sur ce créneau."""
        try:
            count = len(self.customer_orders) if self.customer_orders else 0
            return max(self.max_orders - count, 0)
        except Exception:
            return self.max_orders

    def is_full(self) -> bool:
        """Indique si le créneau est complet."""
        return self.remaining_capacity() <= 0

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<DeliverySlot(id={self.id}, date={self.date}, "
            f"start={self.start_time}, end={self.end_time}, "
            f"available={self.available}, max_orders={self.max_orders})>"
        )
