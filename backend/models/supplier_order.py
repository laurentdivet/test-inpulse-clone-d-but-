#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : SupplierOrder (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Représente une commande passée à un fournisseur.

Chaque commande peut être liée à :
 - un fournisseur (Supplier)
 - un magasin émetteur (Store)
 - plusieurs lignes d’achat (Purchase)
 - des alertes (AlertLog) générées durant le pipeline

✅ Cohérence ORM ↔ MySQL
✅ Alignée avec Supplier, Store, Purchase et AlertLog
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class SupplierOrder(Base):
    """
    Table : supplier_orders
    -----------------------
    Commandes passées à un fournisseur (par un magasin éventuel).
    """

    __tablename__ = "supplier_orders"
    __module__ = "backend.models.supplier_order"

    __table_args__ = (
        sa.Index("ix_supplierorder_supplier_id", "supplier_id"),
        sa.Index("ix_supplierorder_store_id", "store_id"),
        sa.Index("ix_supplierorder_order_date", "order_date"),
        sa.Index("ix_supplierorder_status", "status"),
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
        comment="Identifiant unique de la commande fournisseur",
    )

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("suppliers.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Fournisseur concerné par la commande",
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Magasin émetteur de la commande (optionnel)",
    )

    status: Mapped[str] = mapped_column(
        sa.Enum(
            "pending",
            "sent",
            "received",
            "cancelled",
            "error",
            name="supplier_order_status_enum",
        ),
        nullable=False,
        server_default=text("'pending'"),
        index=True,
        comment="Statut de la commande fournisseur",
    )

    total_amount: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Montant total estimé de la commande fournisseur (€)",
    )

    order_date: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        index=True,
        server_default=func.current_timestamp(),
        comment="Date d’émission de la commande fournisseur",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de l’enregistrement",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de la commande fournisseur",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    supplier: Mapped["Supplier | None"] = relationship(
        "Supplier",
        back_populates="supplier_orders",
        lazy="selectin",
        passive_deletes=True,
        doc="Fournisseur lié à cette commande fournisseur.",
    )

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="supplier_orders",
        lazy="selectin",
        passive_deletes=True,
        doc="Magasin ayant émis la commande (si applicable).",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="supplier_order",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Lignes d'achat associées à cette commande fournisseur.",
    )

    alerts: Mapped[list["AlertLog"]] = relationship(
        "AlertLog",
        back_populates="supplier_order",
        cascade="save-update, merge",
        passive_deletes=True,
        lazy="selectin",
        doc="Alertes générées par le pipeline pour cette commande fournisseur.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> float:
        """Recalcule le total de la commande en agrégeant les coûts des lignes d'achat."""
        try:
            self.total_amount = round(
                sum(float(p.total_cost or 0.0) for p in (self.purchases or [])), 2
            )
        except Exception:
            self.total_amount = 0.0
        return self.total_amount

    def mark_sent(self) -> None:
        """Marque la commande comme envoyée."""
        self.status = "sent"

    def mark_received(self) -> None:
        """Marque la commande comme reçue."""
        self.status = "received"

    def mark_error(self, message: str | None = None) -> None:
        """Marque la commande comme en erreur (optionnellement avec message)."""
        self.status = "error"
        if message:
            self.status += f" ({message})"

    def cancel(self, reason: str | None = None) -> None:
        """Annule la commande avec raison facultative."""
        self.status = "cancelled"
        if reason:
            self.status += f" ({reason})"

    def as_dict(self) -> dict:
        """Retourne une version simplifiée du modèle (API/dashboard)."""
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None),
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "status": self.status,
            "total_amount": float(self.total_amount or 0.0),
            "order_date": self.order_date.isoformat() if self.order_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<SupplierOrder(id={self.id}, supplier_id={self.supplier_id}, "
            f"store_id={self.store_id}, status='{self.status}', "
            f"total={self.total_amount})>"
        )
