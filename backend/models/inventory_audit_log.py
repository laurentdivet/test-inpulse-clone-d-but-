#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modèle : InventoryAuditLog (Délice’Go v14.x STABLE)
--------------------------------------------------
Journalisation des ajustements de stock :

 - Article concerné
 - Ancienne et nouvelle quantité
 - Différence
 - Utilisateur responsable (ou None si automatique)
 - Commentaire optionnel
 - Timestamp MySQL stable

Compatible SQLAlchemy 2.x / MySQL 8.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from datetime import datetime
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.inventory_item import InventoryItem
    from backend.models.user import User


class InventoryAuditLog(Base):
    """
    Table : inventory_audit_logs
    Historique complet des corrections / ajustements de stock.
    """

    __tablename__ = "inventory_audit_logs"
    __module__ = "backend.models.inventory_audit_log"

    __table_args__ = (
        sa.Index("ix_auditlog_item_id", "inventory_item_id"),
        sa.Index("ix_auditlog_user_id", "user_id"),
        sa.Index("ix_auditlog_created_at", "created_at"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # Colonnes
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="ID unique du log d'audit",
    )

    inventory_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "inventory_items.id",
            name="fk_inventoryauditlog_item",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="Article concerné par la modification",
    )

    old_qty: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité avant modification",
    )

    new_qty: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité après modification",
    )

    difference: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Écart enregistré",
    )

    user_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "users.id",
            name="fk_inventoryauditlog_user",
            ondelete="SET NULL",
            onupdate="CASCADE",
        ),
        nullable=True,
        comment="Utilisateur responsable (NULL si automatique)",
    )

    note: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Commentaire ou justification",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage MySQL",
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    inventory_item: Mapped["InventoryItem"] = relationship(
        "InventoryItem",
        back_populates="audit_entries",
        lazy="selectin",
    )

    user: Mapped["User | None"] = relationship(
        "User",
        back_populates="inventory_audit_logs",
        lazy="selectin",
    )

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    def compute_difference(self) -> Decimal:
        """
        Calcule: difference = new_qty - old_qty
        """
        try:
            d = Decimal(self.new_qty or 0) - Decimal(self.old_qty or 0)
            self.difference = d.quantize(Decimal("0.001"))
        except Exception:
            self.difference = Decimal("0.000")

        return self.difference

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "inventory_item_id": self.inventory_item_id,
            "item_name": getattr(self.inventory_item, "name", None),
            "old_qty": float(self.old_qty or 0),
            "new_qty": float(self.new_qty or 0),
            "difference": float(self.difference or 0),
            "user_id": self.user_id,
            "user_name": getattr(self.user, "username", None) if self.user else None,
            "note": self.note,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    # ============================================================
    # Représentation
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<InventoryAuditLog(id={self.id}, item={self.inventory_item_id}, "
            f"old={self.old_qty}, new={self.new_qty}, diff={self.difference}, "
            f"user={self.user_id}, note='{self.note}')>"
        )
