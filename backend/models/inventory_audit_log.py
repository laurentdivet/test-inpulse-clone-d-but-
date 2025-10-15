#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📜 Modèle : InventoryAuditLog (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Historique des modifications de stock d’un article d’inventaire.
Chaque entrée enregistre :
 - l’article concerné
 - l’ancienne et la nouvelle quantité
 - la différence
 - l’utilisateur ou processus ayant initié la modification
 - une note éventuelle (raison, commentaire)
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class InventoryAuditLog(Base):
    """
    Table : inventory_audit_logs
    ----------------------------
    Journal des ajustements de stock pour les articles d’inventaire.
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
    # 🧱 Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de l’entrée d’audit",
    )

    inventory_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("inventory_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Article d’inventaire concerné par l’ajustement",
    )

    old_qty: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Quantité avant la modification",
    )

    new_qty: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Quantité après la modification",
    )

    difference: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Écart entre la nouvelle et l’ancienne quantité",
    )

    user_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("users.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Utilisateur ou processus ayant effectué la modification",
    )

    note: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Raison ou commentaire associé à la modification",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="Date et heure de l’enregistrement de l’audit",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    inventory_item: Mapped["InventoryItem"] = relationship(
        "InventoryItem",
        back_populates="audit_entries",  # ✅ renommé pour éviter le conflit avec AlertLog
        lazy="joined",
        doc="Article d’inventaire associé à ce log d’audit.",
    )

    user: Mapped["User | None"] = relationship(
        "User",
        lazy="joined",
        doc="Utilisateur à l’origine de la modification (si applicable).",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def compute_difference(self) -> float:
        """Recalcule la différence entre les quantités ancienne et nouvelle."""
        try:
            self.difference = round(float(self.new_qty or 0.0) - float(self.old_qty or 0.0), 2)
        except Exception:
            self.difference = 0.0
        return self.difference

    def as_dict(self) -> dict:
        """Retourne une représentation JSON exploitable (API / dashboard)."""
        return {
            "id": self.id,
            "inventory_item_id": self.inventory_item_id,
            "item_name": getattr(self.inventory_item, "name", None),
            "old_qty": float(self.old_qty or 0.0),
            "new_qty": float(self.new_qty or 0.0),
            "difference": float(self.difference or 0.0),
            "user_id": self.user_id,
            "user_name": getattr(self.user, "username", None),
            "note": self.note,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<InventoryAuditLog(id={self.id}, item_id={self.inventory_item_id}, "
            f"old_qty={self.old_qty}, new_qty={self.new_qty}, "
            f"diff={self.difference}, user_id={self.user_id}, note='{self.note}')>"
        )
