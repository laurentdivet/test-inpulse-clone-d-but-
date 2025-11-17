#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : BOM (Bill of Materials) – Délice’Go v14.x STABLE
------------------------------------------------------------
Nomenclature de production d’un produit fini (MenuItem).

 - Compatible SQLAlchemy 2.0
 - Relations cohérentes avec MenuItem et BOMItem
 - Support multi-versions
 - Alembic autogenerate OK
============================================================
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text

# Base unique
from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.menu_item import MenuItem
    from backend.models.bom_item import BOMItem


class BOM(Base):
    """
    Table : boms
    Nomenclature de production (v1, v2, …).
    """

    __tablename__ = "boms"
    __module__ = "backend.models.bom"

    __table_args__ = (
        sa.UniqueConstraint("menu_item_id", "version", name="uq_bom_menuitem_version"),
        sa.Index("ix_bom_menu_item", "menu_item_id"),
        sa.Index("ix_bom_version", "version"),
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
        comment="Identifiant unique de la nomenclature"
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "menu_items.id",
            name="fk_bom_menu_item",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="Produit fini associé"
    )

    version: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Version de la recette / nomenclature"
    )

    name: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Nom optionnel de la version"
    )

    is_active: Mapped[bool] = mapped_column(
        sa.Boolean,
        nullable=False,
        server_default=text("1"),
        comment="Version active ?"
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    )

    # ============================================================
    # Relations
    # ============================================================

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="boms",
        lazy="selectin",
    )

    bom_items: Mapped[list["BOMItem"]] = relationship(
        "BOMItem",
        back_populates="bom",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # ============================================================
    # Utils
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "version": self.version,
            "name": self.name,
            "is_active": bool(self.is_active),
            "item_count": len(self.bom_items or []),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return (
            f"<BOM(id={self.id}, menu_item_id={self.menu_item_id}, "
            f"version={self.version}, active={self.is_active})>"
        )
