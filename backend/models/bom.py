#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧾 Modèle : BOM (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Représente une nomenclature (Bill of Materials) associée
à un produit fini (MenuItem).

Chaque BOM contient plusieurs BOMItem (ingrédients et quantités).
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class BOM(Base):
    """
    Table : boms
    -------------
    Nomenclature de production pour un MenuItem donné.
    """

    __tablename__ = "boms"
    __module__ = "backend.models.bom"

    __table_args__ = (
        sa.UniqueConstraint("menu_item_id", "version", name="uq_bom_menuitem_version"),
        sa.Index("ix_bom_menu_item_id", "menu_item_id"),
        sa.Index("ix_bom_version", "version"),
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
        comment="Identifiant unique de la nomenclature",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Produit fini associé à cette nomenclature",
    )

    version: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Numéro de version de la nomenclature (1, 2, ...)",
    )

    description: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Description libre ou note technique sur la nomenclature",
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="Indique si cette nomenclature est active",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        comment="Date de création de la nomenclature",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de la nomenclature",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="boms",
        lazy="selectin",
        doc="Produit fini associé à cette nomenclature.",
    )

    bom_items: Mapped[list["BOMItem"]] = relationship(
        "BOMItem",
        back_populates="bom",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Liste des ingrédients (BOMItem) composant cette nomenclature.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def total_cost(self) -> float:
        """Calcule le coût total de la nomenclature (somme des ingrédients × coût unitaire)."""
        try:
            return round(sum(item.total_cost() for item in self.bom_items), 2)
        except Exception:
            return 0.0

    def as_dict(self) -> dict:
        """Représentation sérialisée complète."""
        return {
            "id": self.id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "version": self.version,
            "description": self.description,
            "is_active": bool(self.is_active),
            "total_cost": self.total_cost(),
            "items": [bi.as_dict() for bi in self.bom_items],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<BOM(id={self.id}, menu_item_id={self.menu_item_id}, "
            f"version={self.version}, active={self.is_active})>"
        )
