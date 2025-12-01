#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modèle : SupplierOrder (Délice’Go v14.x Stable)
-----------------------------------------------
Représente une commande fournisseur passée par un magasin ou
le laboratoire Délice’Go.

Liens :
 - Supplier
 - Store
 - Purchase (lignes d’achat)
 - AlertLog (pipeline approvisionnement)
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Base ORM unique du projet
from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.supplier import Supplier
    from backend.models.store import Store
    from backend.models.purchase import Purchase
    from backend.models.alert_log import AlertLog
    from backend.models.reception_detail import ReceptionDetail


class SupplierOrder(Base):
    """
    Table : supplier_orders
    Commandes envoyées aux fournisseurs (matières premières,
    emballages, boissons, etc.).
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
    # Identité
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la commande fournisseur",
    )

    # ============================================================
    # Références
    # ============================================================

    supplier_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "suppliers.id",
            name="fk_supplierorder_supplier",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="ID du fournisseur associé",
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "stores.id",
            name="fk_supplierorder_store",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="ID du magasin émetteur de la commande",
    )

    # ============================================================
    # Statut & montants
    # ============================================================

    status: Mapped[str] = mapped_column(
        sa.Enum(
            "pending",     # créée mais pas envoyée
            "sent",        # envoyée
            "received",    # reçue
            "cancelled",   # annulée
            "error",       # erreur pipeline
            name="supplier_order_status_enum",
        ),
        nullable=False,
        server_default=text("'pending'"),
        comment="Statut de la commande fournisseur",
    )

    total_amount: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Montant total estimé de la commande (HT)",
    )

    order_date: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d'émission de la commande",
    )

    # ============================================================
    # Métadonnées
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour",
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    supplier: Mapped["Supplier | None"] = relationship(
        "Supplier",
        back_populates="supplier_orders",
        lazy="selectin",
        doc="Fournisseur concerné par la commande.",
    )

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="supplier_orders",
        lazy="selectin",
        doc="Magasin émetteur.",
    )

    purchases: Mapped[list["Purchase"]] = relationship(
        "Purchase",
        back_populates="supplier_order",
        lazy="selectin",
        cascade="save-update, merge",
        doc="Lignes d'achat associées à cette commande.",
    )

    alerts: Mapped[list["AlertLog"]] = relationship(
        "AlertLog",
        back_populates="supplier_order",
        lazy="selectin",
        cascade="save-update, merge",
        doc="Alertes liées à cette commande (pipeline).",
    )

    reception_details: Mapped[list["ReceptionDetail"]] = relationship(
        "ReceptionDetail",
        back_populates="supplier_order",
        lazy="selectin",
        cascade="all, delete-orphan",
        doc="Détails de réception de marchandise pour cette commande.",
    )

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> float:
        """Calcule le montant total en additionnant les lignes d'achat."""
        from decimal import Decimal as _D

        try:
            total = _D("0.00")
            for p in (self.purchases or []):
                total += _D(str(p.total_cost or 0))
            self.total_amount = total.quantize(_D("0.01"))
        except Exception:
            self.total_amount = Decimal("0.00")
        return float(self.total_amount or 0.0)

    def mark_sent(self) -> None:
        self.status = "sent"

    def mark_received(self) -> None:
        self.status = "received"

    def mark_error(self) -> None:
        self.status = "error"

    def cancel(self) -> None:
        self.status = "cancelled"

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "supplier_id": self.supplier_id,
            "supplier_name": getattr(self.supplier, "name", None)
            if self.supplier else None,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None)
            if self.store else None,
            "status": self.status,
            "total_amount": float(self.total_amount or 0.0),
            "order_date": self.order_date.isoformat() if self.order_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<SupplierOrder(id={self.id}, supplier_id={self.supplier_id}, "
            f"store_id={self.store_id}, status='{self.status}', "
            f"total={self.total_amount})>"
        )
