#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
👤 Modèle ORM : Customer – Délice’Go v14.3 FULL STABLE
------------------------------------------------------------
Client interne/externe (CRM + commandes e-commerce).

Inclut :
 - Commandes internes (Order)
 - Commandes e-commerce (CustomerOrder)
 - Total dépensé
 - Dernière commande
 - Nom complet auto-généré
============================================================
"""

from __future__ import annotations
from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text

from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.order import Order
    from backend.models.customer_order import CustomerOrder


class Customer(Base):
    __tablename__ = "customers"
    __module__ = "backend.models.customer"

    __table_args__ = (
        sa.UniqueConstraint("email", name="uq_customer_email"),
        sa.Index("ix_customer_email", "email"),
        sa.Index("ix_customer_first_name", "first_name"),
        sa.Index("ix_customer_last_name", "last_name"),
        sa.Index("ix_customer_city", "city"),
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
        comment="Identifiant unique du client",
    )

    first_name: Mapped[str] = mapped_column(
        sa.String(120, collation="utf8mb4_unicode_ci"),
        nullable=False,
        comment="Prénom du client",
    )

    last_name: Mapped[str] = mapped_column(
        sa.String(120, collation="utf8mb4_unicode_ci"),
        nullable=False,
        comment="Nom du client",
    )

    name: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Nom complet formaté (optionnel)",
    )

    email: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        unique=True,
        comment="Adresse email unique (peut être NULL pour clients internes)",
    )

    phone: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Numéro de téléphone",
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Ville",
    )

    country: Mapped[str] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'France'"),
        comment="Pays",
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="1 = actif, 0 = inactif",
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

    orders: Mapped[list["Order"]] = relationship(
        "Order",
        back_populates="customer",
        lazy="selectin",
        cascade="all, delete-orphan",
        passive_deletes=True,
        doc="Commandes internes (magasin, laboratoire)",
    )

    customer_orders: Mapped[list["CustomerOrder"]] = relationship(
        "CustomerOrder",
        back_populates="customer",
        lazy="selectin",
        cascade="all, delete-orphan",
        passive_deletes=True,
        doc="Commandes e-commerce",
    )

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def total_spent(self) -> float:
        """Montant total dépensé sur tous les canaux."""
        try:
            t1 = sum(float(o.total_amount or 0) for o in (self.orders or []))
            t2 = sum(float(o.total_amount or 0) for o in (self.customer_orders or []))
            return round(t1 + t2, 2)
        except Exception:
            return 0.0

    def last_order_date(self) -> datetime | None:
        """Retourne la date de la dernière commande."""
        try:
            dates = []
            if self.orders:
                dates += [o.created_at for o in self.orders if o.created_at]
            if self.customer_orders:
                dates += [o.created_at for o in self.customer_orders if o.created_at]
            return max(dates) if dates else None
        except Exception:
            return None

    def ensure_full_name(self) -> None:
        """Construit automatiquement `name` si vide."""
        full = f"{self.first_name} {self.last_name}".strip()
        if not self.name:
            self.name = full or None

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        last = self.last_order_date()
        full = self.name or f"{self.first_name} {self.last_name}".strip()

        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "name": full,
            "email": self.email,
            "phone": self.phone,
            "city": self.city,
            "country": self.country,
            "is_active": bool(self.is_active),
            "total_spent": self.total_spent(),
            "last_order_date": last.isoformat() if last else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        full = self.name or f"{self.first_name} {self.last_name}".strip()
        return (
            f"<Customer(id={self.id}, name='{full}', "
            f"email='{self.email}', city='{self.city}', active={self.is_active})>"
        )
