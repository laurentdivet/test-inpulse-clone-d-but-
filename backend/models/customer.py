#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : Customer (harmonisé DB + ORM stable)
------------------------------------------------------------
Représente un client (particulier ou professionnel).
Permet d’historiser ses commandes et d’en extraire des statistiques :
 - chiffre d’affaires cumulé
 - date de dernière commande
 - statut actif/inactif
============================================================
"""

from __future__ import annotations
from datetime import datetime
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Customer(Base):
    __tablename__ = "customers"
    __table_args__ = (
        sa.UniqueConstraint("email", name="uq_customer_email"),
        sa.Index("ix_customer_email", "email"),
        sa.Index("ix_customer_name", "name"),
        sa.Index("ix_customer_city", "city"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du client",
    )

    name: Mapped[str] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=False,
        comment="Nom complet du client (particulier ou entreprise)",
    )

    email: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        unique=True,
        comment="Adresse email unique du client (peut être NULL si non communiquée)",
    )

    phone: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Numéro de téléphone du client",
    )

    city: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Ville du client",
    )

    country: Mapped[str] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'France'"),
        comment="Pays du client",
    )

    is_active: Mapped[bool] = mapped_column(
        sa.Boolean(create_constraint=False).with_variant(mysql.TINYINT(1), "mysql"),
        nullable=False,
        server_default=text("1"),
        comment="Client actif (1) ou inactif (0)",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création du client dans le système",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour du profil client",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    orders: Mapped[list["Order"]] = relationship(
        "Order",
        back_populates="customer",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Commandes internes passées par ce client.",
    )

    customer_orders: Mapped[list["CustomerOrder"]] = relationship(
        "CustomerOrder",
        back_populates="customer",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Commandes client (API publique / e-commerce).",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def total_spent(self) -> float:
        """Retourne le total dépensé par le client sur toutes ses commandes."""
        try:
            total_internal = sum(float(o.total_amount or 0.0) for o in self.orders)
            total_external = sum(float(o.total_amount or 0.0) for o in self.customer_orders)
            return round(total_internal + total_external, 2)
        except Exception:
            return 0.0

    def last_order_date(self) -> datetime | None:
        """Retourne la date de la dernière commande passée (toutes sources confondues)."""
        try:
            dates = []
            if self.orders:
                dates.extend([o.created_at for o in self.orders if o.created_at])
            if self.customer_orders:
                dates.extend([o.created_at for o in self.customer_orders if o.created_at])
            return max(dates) if dates else None
        except Exception:
            return None

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "city": self.city,
            "country": self.country,
            "is_active": bool(self.is_active),
            "total_spent": self.total_spent(),
            "last_order_date": (
                self.last_order_date().isoformat() if self.last_order_date() else None
            ),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<Customer(id={self.id}, name='{self.name}', "
            f"email='{self.email}', city='{self.city}', active={self.is_active})>"
        )
