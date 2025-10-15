#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🏭 Modèles : ProductionBatch / BOM / BOMItem (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Regroupe :
 - ProductionBatch : lots de fabrication produits dans un laboratoire
 - BOM (Bill of Materials) : nomenclatures recette versionnées
 - BOMItem : composants et quantités pour chaque nomenclature

Relations :
 - MenuItem (produit fini)
 - Ingredient (matière première)
 - Store (laboratoire / atelier)
============================================================
"""

from __future__ import annotations
from datetime import datetime, date
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy.sql import func, text

from backend.db import Base

# ============================================================
# 🧱 Modèle : ProductionBatch
# ============================================================
class ProductionBatch(Base):
    """
    Table : production_batches
    --------------------------
    Représente un lot de production pour un produit fini,
    préparé dans un laboratoire ou atelier.
    """

    __tablename__ = "production_batches"
    __module__ = "backend.models.production"

    __table_args__ = (
        sa.Index("ix_batch_menu_item_id", "menu_item_id"),
        sa.Index("ix_batch_lab_store_id", "lab_store_id"),
        sa.Index("ix_batch_production_date", "production_date"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du lot de production",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Produit fini fabriqué (FK → menu_items.id)",
    )

    lab_store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Laboratoire / atelier de production (FK → stores.id)",
    )

    quantity_produced: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Quantité totale produite (unités, kg, L, etc.)",
    )

    production_date: Mapped[date] = mapped_column(
        sa.Date,
        nullable=False,
        comment="Date de production du lot",
    )

    note: Mapped[str | None] = mapped_column(
        sa.String(255, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Observation ou commentaire sur le lot (test, perte, etc.)",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d’enregistrement du lot de production",
    )

    # === Relations ===
    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="production_batches",
        lazy="selectin",
        passive_deletes=True,
        doc="Produit fini associé à ce lot de production.",
    )

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="production_batches",
        lazy="selectin",
        passive_deletes=True,
        doc="Laboratoire ou atelier ayant produit le lot.",
    )

    # === Validation ===
    @validates("quantity_produced")
    def _validate_quantity(self, key: str, value) -> Decimal:
        if value is None:
            return Decimal("0.00")
        if isinstance(value, (int, float)):
            value = Decimal(str(value))
        return max(value, Decimal("0.00")).quantize(Decimal("0.01"))

    # === Sérialisation ===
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
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<ProductionBatch(id={self.id}, item_id={self.menu_item_id}, "
            f"qty={self.quantity_produced}, date={self.production_date})>"
        )


# ============================================================
# 🧱 Modèle : BOM (Bill of Materials)
# ============================================================
class BOM(Base):
    """
    Table : boms
    ------------
    Représente une nomenclature (recette) associée à un produit fini,
    versionnée pour gérer les évolutions de formulation.
    """

    __tablename__ = "boms"
    __module__ = "backend.models.production"

    __table_args__ = (
        sa.Index("ix_bom_menu_item_id", "menu_item_id"),
        sa.UniqueConstraint("menu_item_id", "version", name="uq_bom_menu_item_version"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la nomenclature (BOM)",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Produit fini concerné par la nomenclature",
    )

    version: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Numéro de version de la nomenclature",
    )

    is_active: Mapped[bool] = mapped_column(
        mysql.TINYINT(1),
        nullable=False,
        server_default=text("1"),
        comment="1 si cette version de la nomenclature est active",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la nomenclature",
    )

    # === Relations ===
    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="boms",
        lazy="selectin",
        passive_deletes=True,
        doc="Produit fini concerné par cette nomenclature.",
    )

    items: Mapped[list["BOMItem"]] = relationship(
        "BOMItem",
        back_populates="bom",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Liste des ingrédients composants cette nomenclature.",
    )

    # === Sérialisation ===
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "version": self.version,
            "is_active": bool(self.is_active),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "ingredients": [item.as_dict() for item in self.items],
        }

    def __repr__(self) -> str:
        return (
            f"<BOM(id={self.id}, item_id={self.menu_item_id}, "
            f"version={self.version}, active={self.is_active})>"
        )


# ============================================================
# 🧱 Modèle : BOMItem
# ============================================================
class BOMItem(Base):
    """
    Table : bom_items
    -----------------
    Représente un ingrédient composant d’une nomenclature (BOM).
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

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de l’ingrédient dans la nomenclature",
    )

    bom_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("boms.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Référence vers la nomenclature parente",
    )

    ingredient_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("ingredients.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Ingrédient inclus dans cette nomenclature",
    )

    qty_per_unit: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité requise pour une unité de produit fini",
    )

    unit: Mapped[str] = mapped_column(
        sa.String(20, collation="utf8mb4_unicode_ci"),
        nullable=False,
        comment="Unité de mesure (ex: g, L, pièce)",
    )

    # === Relations ===
    bom: Mapped["BOM"] = relationship(
        "BOM",
        back_populates="items",
        lazy="selectin",
        passive_deletes=True,
        doc="Nomenclature à laquelle cet ingrédient appartient.",
    )

    ingredient: Mapped["Ingredient"] = relationship(
        "Ingredient",
        back_populates="bom_items",
        lazy="selectin",
        passive_deletes=True,
        doc="Ingrédient inclus dans cette nomenclature.",
    )

    # === Validation ===
    @validates("qty_per_unit")
    def _validate_qty(self, key: str, value) -> Decimal:
        """Valide et normalise la quantité à 3 décimales."""
        if value is None:
            return Decimal("0.000")
        if isinstance(value, (int, float)):
            value = Decimal(str(value))
        return max(value, Decimal("0.000")).quantize(Decimal("0.001"))

    # === Sérialisation ===
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "bom_id": self.bom_id,
            "ingredient_id": self.ingredient_id,
            "ingredient_name": getattr(self.ingredient, "name", None),
            "qty_per_unit": float(self.qty_per_unit or 0.0),
            "unit": self.unit,
        }

    def __repr__(self) -> str:
        return (
            f"<BOMItem(id={self.id}, ingredient_id={self.ingredient_id}, "
            f"qty={self.qty_per_unit}{self.unit})>"
        )
