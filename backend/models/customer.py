#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
👤 Modèle : Customer (Délice’Go v11.0 Stable ✅)
------------------------------------------------------------
Représente un client (particulier ou professionnel).
Permet d’historiser ses commandes internes (magasin/labo)
et externes (e-commerce), pour analyse et CRM.

Fonctionnalités :
 - Historique des commandes
 - Total cumulé des dépenses
 - Date de dernière commande
 - Statut actif/inactif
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
    """
    Table : customers
    -----------------
    Représente un client unique du système Délice’Go (CRM + ventes).
    """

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
    # 🧱 Colonnes principales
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
        comment="Nom complet (facultatif, utile pour la recherche plein texte)",
    )

    email: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,  # autorisé si commande sans email
        unique=True,
        comment="Adresse e-mail unique du client (NULL si non communiquée)",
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
        mysql.TINYINT(1),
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

    # --- Commandes internes (magasin / laboratoire) ---
    orders: Mapped[list["Order"]] = relationship(
        "Order",
        back_populates="customer",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Commandes internes (magasin/labo) liées à ce client.",
    )

    # --- Commandes e-commerce (frontend public) ---
    customer_orders: Mapped[list["CustomerOrder"]] = relationship(
        "CustomerOrder",
        back_populates="customer",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Commandes e-commerce passées par ce client (via API publique).",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def total_spent(self) -> float:
        """Retourne le total dépensé (ventes internes + e-commerce)."""
        try:
            total_internal = sum(float(o.total_amount or 0.0) for o in (self.orders or []))
            total_external = sum(float(o.total_amount or 0.0) for o in (self.customer_orders or []))
            return round(total_internal + total_external, 2)
        except Exception:
            return 0.0

    def last_order_date(self) -> datetime | None:
        """Retourne la date de la dernière commande (toutes sources confondues)."""
        try:
            dates: list[datetime] = []
            if self.orders:
                dates.extend([o.created_at for o in self.orders if o.created_at])
            if self.customer_orders:
                dates.extend([o.created_at for o in self.customer_orders if o.created_at])
            return max(dates) if dates else None
        except Exception:
            return None

    def ensure_full_name(self) -> None:
        """Complète automatiquement `name` = 'Prénom Nom' si absent."""
        if not self.name:
            fn = (self.first_name or "").strip()
            ln = (self.last_name or "").strip()
            full = f"{fn} {ln}".strip()
            self.name = full or None

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne la représentation JSON simplifiée pour API / dashboard."""
        full_name = self.name or f"{self.first_name} {self.last_name}".strip()
        last_date = self.last_order_date()
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "name": full_name,
            "email": self.email,
            "phone": self.phone,
            "city": self.city,
            "country": self.country,
            "is_active": bool(self.is_active),
            "total_spent": self.total_spent(),
            "last_order_date": last_date.isoformat() if last_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        full_name = self.name or f"{self.first_name} {self.last_name}".strip()
        return (
            f"<Customer(id={self.id}, name='{full_name}', "
            f"email='{self.email}', city='{self.city}', active={self.is_active})>"
        )
