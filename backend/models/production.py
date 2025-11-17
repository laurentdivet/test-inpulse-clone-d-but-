#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🏭 Modèles : ProductionBatch / BOM / BOMItem
Délice’Go v14.x — ORM SQLAlchemy 2.0 Stable
------------------------------------------------------------
 - ProductionBatch : lots de fabrication
 - BOM : nomenclature versionnée
 - BOMItem : ingrédients par nomenclature
============================================================
"""

from __future__ import annotations
from datetime import datetime, date
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy.sql import func, text

from backend.core.database import Base


# ============================================================
# 🏭 Modèle : ProductionBatch
# ============================================================

class ProductionBatch(Base):
    """
    Lot de fabrication d’un produit fini (MenuItem) pour un laboratoire.
    """

    __tablename__ = "production_batches"
    __module__ = "backend.models.production"

    __table_args__ = (
        sa.Index("ix_prodbatch_menu_item_id", "menu_item_id"),
        sa.Index("ix_prodbatch_lab_store_id", "lab_store_id"),
        sa.Index("ix_prodbatch_production_date", "production_date"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ========== Colonnes ==========
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )

    lab_store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )

    quantity_produced: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 2),
        nullable=False,
        server_default=text("0.00"),
    )

    production_date: Mapped[date] = mapped_column(
        sa.Date(),
        nullable=False,
    )

    note: Mapped[str | None] = mapped_column(
        sa.String(255),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )

    # ========== Relations ==========
    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="production_batches",
        lazy="selectin",
    )

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="production_batches",
        lazy="selectin",
    )

    # ========== Validation ==========
    @validates("quantity_produced")
    def _validate_qty(self, key, value):
        if value is None:
            return Decimal("0.00")
        if isinstance(value, (int, float)):
            value = Decimal(str(value))
        return max(value, Decimal("0.00")).quantize(Decimal("0.01"))

    # ========== Sérialisation ==========
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "lab_store_id": self.lab_store_id,
            "lab_store_name": getattr(self.store, "name", None),
            "quantity_produced": float(self.quantity_produced or 0.0),
            "production_date": self.production_date.isoformat(),
            "note": self.note,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self):
        return (
            f"<ProductionBatch(id={self.id}, item={self.menu_item_id}, "
            f"qty={self.quantity_produced}, date={self.production_date})>"
        )


# ============================================================
# 🧱 Modèle : BOM
# ============================================================

class BOM(Base):
    """
    Nomenclature versionnée d’un produit (MenuItem).
    """

    __tablename__ = "boms"
    __module__ = "backend.models.production"

    __table_args__ = (
        sa.Index("ix_bom_menu_item_id", "menu_item_id"),
        sa.UniqueConstraint("menu_item_id", "version", name="uq_bom_version"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ========== Colonnes ==========
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )

    version: Mapped[int] = mapped_column(
        sa.Integer(),
        nullable=False,
        server_default=text("1"),
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )

    # ========== Relations ==========
    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="boms",
        lazy="selectin",
    )

    items: Mapped[list["BOMItem"]] = relationship(
        "BOMItem",
        back_populates="bom",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # ========== Sérialisation ==========
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "version": self.version,
            "is_active": bool(self.is_active),
            "created_at": self.created_at.isoformat(),
            "ingredients": [i.as_dict() for i in self.items],
        }

    def __repr__(self):
        return (
            f"<BOM(id={self.id}, menu_item={self.menu_item_id}, "
            f"version={self.version}, active={self.is_active})>"
        )


# ============================================================
# 🧱 Modèle : BOMItem
# ============================================================

class BOMItem(Base):
    """
    Ingrédient d’une nomenclature (BOM).
    """

    __tablename__ = "bom_items"
    __module__ = "backend.models.production"

    __table_args__ = (
        sa.Index("ix_bomitem_bom_id", "bom_id"),
        sa.Index("ix_bomitem_ingredient_id", "ingredient_id"),
        sa.UniqueConstraint("bom_id", "ingredient_id", name="uq_bomitem_unique"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ========== Colonnes ==========
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
    )

    bom_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("boms.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )

    ingredient_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("ingredients.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )

    qty_per_unit: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 3),
        nullable=False,
        server_default=text("0.000"),
    )

    unit: Mapped[str] = mapped_column(
        sa.String(20),
        nullable=False,
    )

    # ========== Relations ==========
    bom: Mapped["BOM"] = relationship(
        "BOM",
        back_populates="bom_items",
        lazy="selectin",
    )

    ingredient: Mapped["Ingredient"] = relationship(
        "Ingredient",
        back_populates="bom_items",
        lazy="selectin",
    )

    # ========== Validation ==========
    @validates("qty_per_unit")
    def _validate_qty(self, key, value):
        if value is None:
            return Decimal("0.000")
        if isinstance(value, (int, float)):
            value = Decimal(str(value))
        return max(value, Decimal("0.000")).quantize(Decimal("0.001"))

    # ========== Sérialisation ==========
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "bom_id": self.bom_id,
            "ingredient_id": self.ingredient_id,
            "ingredient_name": getattr(self.ingredient, "name", None),
            "qty_per_unit": float(self.qty_per_unit or 0.0),
            "unit": self.unit,
        }

    def __repr__(self):
        return (
            f"<BOMItem(id={self.id}, ingredient={self.ingredient_id}, "
            f"qty={self.qty_per_unit}{self.unit})>"
        )
