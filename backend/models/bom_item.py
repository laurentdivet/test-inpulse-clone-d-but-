#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🔧 Modèle ORM : BOMItem – Délice’Go v14.x FULL STABLE
------------------------------------------------------------
Élément d’une nomenclature (BOM) :
 - ingrédient utilisé
 - quantité
 - unité
 - taux de perte (%)
 - calcul de coût via Decimal

Compatibilité :
 - SQLAlchemy 2.0
 - MySQL 8 (utf8mb4)
 - BOM v14.x
 - Ingredient v14.x
============================================================
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

# Base ORM unique
from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.bom import BOM
    from backend.models.ingredient import Ingredient


class BOMItem(Base):
    """
    Table : bom_items
    Élément d'une nomenclature (BOM).
    """

    __tablename__ = "bom_items"
    __module__ = "backend.models.bom_item"

    __table_args__ = (
        sa.UniqueConstraint("bom_id", "ingredient_id", name="uq_bomitem_bom_ingredient"),
        sa.Index("ix_bomitem_bom_id", "bom_id"),
        sa.Index("ix_bomitem_ingredient_id", "ingredient_id"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="ID unique de la ligne de BOM",
    )

    bom_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "boms.id",
            name="fk_bomitem_bom",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="ID de la nomenclature parente",
    )

    ingredient_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "ingredients.id",
            name="fk_bomitem_ingredient",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="Ingrédient utilisé",
    )

    quantity: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 3),
        nullable=False,
        server_default=text("0.000"),
        comment="Quantité utilisée",
    )

    unit: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Unité spécifique (si différente de l’ingrédient)",
    )

    wastage_rate: Mapped[Decimal] = mapped_column(
        sa.Numeric(6, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Taux de perte (%)",
    )

    created_at = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    updated_at = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    bom: Mapped["BOM"] = relationship(
        "BOM",
        back_populates="bom_items",
        lazy="selectin",
        passive_deletes=True,
    )

    ingredient: Mapped["Ingredient"] = relationship(
        "Ingredient",
        back_populates="bom_items",
        lazy="selectin",
        passive_deletes=True,
    )

    # ============================================================
    # Validations
    # ============================================================

    @validates("quantity")
    def _validate_quantity(self, key: str, value) -> Decimal:
        if value is None:
            return Decimal("0.000")
        if not isinstance(value, Decimal):
            value = Decimal(str(value))
        return max(value, Decimal("0.000")).quantize(Decimal("0.001"))

    @validates("wastage_rate")
    def _validate_wastage_rate(self, key: str, value) -> Decimal:
        if value is None:
            return Decimal("0.00")
        if not isinstance(value, Decimal):
            value = Decimal(str(value))
        return max(value, Decimal("0.00")).quantize(Decimal("0.01"))

    # ============================================================
    # Calculs utilitaires
    # ============================================================

    def total_cost(self) -> float:
        """
        Coût total = coût_unitaire × quantité × (1 + perte/100)
        Utilisation exclusive de Decimal.
        """

        try:
            unit_cost = Decimal(str(
                getattr(self.ingredient, "cost", 0)
            ) or "0")

            qty = self.quantity or Decimal("0.000")
            waste = self.wastage_rate or Decimal("0.00")

            factor = Decimal("1.00") + (waste / Decimal("100.00"))
            total = (unit_cost * qty * factor).quantize(Decimal("0.01"))
            return float(total)

        except Exception:
            return 0.0

    # ============================================================
    # Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "bom_id": self.bom_id,
            "ingredient_id": self.ingredient_id,
            "ingredient_name": getattr(self.ingredient, "name", None),
            "quantity": float(self.quantity or 0.0),
            "unit": self.unit or getattr(self.ingredient, "unit", None),
            "wastage_rate": float(self.wastage_rate or 0.0),
            "cost_unit": float(getattr(self.ingredient, "cost", 0.0) or 0.0),
            "total_cost": self.total_cost(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<BOMItem(id={self.id}, bom_id={self.bom_id}, "
            f"ingredient_id={self.ingredient_id}, qty={self.quantity}, "
            f"waste={self.wastage_rate}%)>"
        )
