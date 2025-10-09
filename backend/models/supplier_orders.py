#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : SupplierOrder (harmonisé DB)
------------------------------------------------------------
Représente une commande passée à un fournisseur.
Utilisée pour générer les bons de commande PDF,
suivre les statuts et les réceptions.
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


# ============================================================
# 📦 Statuts possibles de commande fournisseur
# ============================================================
SUPPLIER_ORDER_STATUS = ("pending", "sent", "received", "cancelled")


class SupplierOrder(Base):
    """
    Table : supplier_orders
    -----------------------
    Contient l'ensemble des commandes passées auprès des fournisseurs.
    """

    __tablename__ = "supplier_orders"
    __table_args__ = (
        sa.Index("ix_supplier_orders_supplier_id", "supplier_id"),
        sa.Index("ix_supplier_orders_order_date", "order_date"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la commande fournisseur",
    )

    supplier_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Fournisseur concerné par la commande",
    )

    order_reference: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        unique=True,
        nullable=True,
        comment="Référence interne ou externe unique de la commande (ex : PO-2025-001)",
    )

    notes: Mapped[str | None] = mapped_column(
        sa.Text(collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Notes ou commentaires internes relatifs à la commande",
    )

    total_amount: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Montant total de la commande (€)",
    )

    currency: Mapped[str] = mapped_column(
        sa.String(10, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'EUR'"),
        comment="Devise utilisée pour la commande",
    )

    # ✅ Harmonisation : ENUM pour correspondance parfaite avec la DB
    status: Mapped[str] = mapped_column(
        sa.Enum(*SUPPLIER_ORDER_STATUS, name="supplier_order_status_enum"),
        nullable=False,
        server_default=text("'pending'"),
        index=True,
        comment="Statut actuel de la commande fournisseur",
    )

    order_date: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d’émission de la commande",
    )

    received_date: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime,
        nullable=True,
        comment="Date de réception effective (si applicable)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création de la commande",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Horodatage de dernière mise à jour de la commande",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="supplier_orders",
        lazy="joined",
        doc="Fournisseur lié à cette commande.",
    )

    items: Mapped[list["SupplierItem"]] = relationship(
        "SupplierItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Lignes d’articles (SupplierItem) associées à la commande.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def compute_total(self) -> float:
        """Recalcule le total de la commande à partir des items liés."""
        try:
            self.total_amount = round(
                sum(float(item.total_cost or 0.0) for item in (self.items or [])), 2
            )
        except Exception:
            self.total_amount = 0.0
        return self.total_amount

    def mark_sent(self) -> None:
        """Marque la commande comme envoyée au fournisseur."""
        self.status = "sent"

    def mark_received(self) -> None:
        """Marque la commande comme reçue et enregistre la date de réception."""
        self.status = "received"
        self.received_date = func.now()

    def cancel(self, reason: str | None = None) -> None:
        """Annule la commande (optionnellement avec une note)."""
        self.status = "cancelled"
        if reason:
            self.notes = (self.notes or "") + f"\n[ANNULATION] {reason}"

    def is_received(self) -> bool:
        """Renvoie True si la commande est marquée comme reçue."""
        return self.status == "received"

    def as_dict(self) -> dict:
        """Retourne une représentation simplifiée (API / dashboard)."""
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None),
            "order_reference": self.order_reference,
            "status": self.status,
            "total_amount": self.total_amount,
            "currency": self.currency,
            "order_date": self.order_date.isoformat() if self.order_date else None,
            "received_date": self.received_date.isoformat() if self.received_date else None,
            "notes": self.notes,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<SupplierOrder(id={self.id}, supplier_id={self.supplier_id}, "
            f"status='{self.status}', total={self.total_amount}, "
            f"currency='{self.currency}', order_date={self.order_date})>"
        )
