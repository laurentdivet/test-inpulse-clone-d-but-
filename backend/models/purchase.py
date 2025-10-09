#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : Purchase (harmonisé DB)
------------------------------------------------------------
Représente un achat réel effectué auprès d’un fournisseur.
Chaque achat est lié à un fournisseur et, le cas échéant,
à un article d’inventaire pour la gestion des coûts et du stock.
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


PURCHASE_STATUS = ("pending", "received", "cancelled")


class Purchase(Base):
    """
    Table : purchases
    -----------------
    Enregistre les achats réels effectués auprès des fournisseurs.
    """

    __tablename__ = "purchases"
    __table_args__ = (
        sa.CheckConstraint(f"status IN {PURCHASE_STATUS}", name="ck_purchase_status_valid"),
        sa.Index("ix_purchase_supplier_id", "supplier_id"),
        sa.Index("ix_purchase_inventory_item_id", "inventory_item_id"),
        sa.Index("ix_purchase_date", "purchase_date"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de l'achat",
    )

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Référence du fournisseur lié à cet achat",
    )

    inventory_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("inventory_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Article d’inventaire concerné (optionnel)",
    )

    quantity: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Quantité achetée (ex: 25 kg, 12 pièces, etc.)",
    )

    unit_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix unitaire d'achat (€ par unité)",
    )

    total_amount: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Montant total de l'achat (calculé automatiquement)",
    )

    currency: Mapped[str] = mapped_column(
        sa.String(10, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'EUR'"),
        comment="Devise utilisée pour cet achat (ex: EUR, USD)",
    )

    status: Mapped[str] = mapped_column(
        sa.String(20, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'received'"),
        comment="Statut de l'achat (pending, received, cancelled)",
    )

    purchase_date: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        index=True,
        server_default=func.current_timestamp(),
        comment="Date effective d'achat ou de réception",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de l'achat",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de l'achat",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="purchases",
        lazy="joined",
        doc="Fournisseur auprès duquel l'achat a été effectué.",
    )

    inventory_item: Mapped["InventoryItem"] = relationship(
        "InventoryItem",
        back_populates="purchases",
        lazy="joined",
        doc="Article d’inventaire correspondant à cet achat (optionnel).",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def compute_total(self) -> None:
        """Recalcule et met à jour le montant total (quantity × unit_price)."""
        try:
            q, p = float(self.quantity or 0), float(self.unit_price or 0)
            self.total_amount = round(q * p, 2)
        except Exception:
            self.total_amount = 0.0

    def as_dict(self) -> dict:
        """Retourne une représentation simplifiée, utile pour API / dashboard."""
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None),
            "inventory_item_id": self.inventory_item_id,
            "inventory_item_name": getattr(self.inventory_item, "name", None),
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "total_amount": self.total_amount,
            "currency": self.currency,
            "status": self.status,
            "purchase_date": self.purchase_date.isoformat() if self.purchase_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<Purchase(id={self.id}, supplier_id={self.supplier_id}, "
            f"inventory_item_id={self.inventory_item_id}, qty={self.quantity}, "
            f"unit_price={self.unit_price}, total_amount={self.total_amount}, "
            f"status='{self.status}')>"
        )
