#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🥣 Modèle : BOMItem (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
Représente un ingrédient spécifique utilisé dans une
nomenclature (BOM), avec sa quantité et son coût.
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class BOMItem(Base):
    """
    Table : bom_items
    -----------------
    Élément constitutif d’une nomenclature (BOM).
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
    # 🧱 Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du composant de nomenclature",
    )

    bom_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("boms.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Identifiant de la nomenclature à laquelle appartient cet ingrédient",
    )

    ingredient_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("ingredients.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Ingrédient utilisé dans cette nomenclature",
    )

    quantity: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Quantité utilisée dans la nomenclature (selon l’unité de l’ingrédient)",
    )

    unit: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Unité spécifique utilisée pour cet ingrédient (si différente de la par défaut)",
    )

    wastage_rate: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Taux de perte ou de gaspillage (%) appliqué à cet ingrédient",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    bom: Mapped["BOM"] = relationship(
        "BOM",
        back_populates="bom_items",
        lazy="selectin",
        doc="Nomenclature (BOM) à laquelle appartient cet ingrédient.",
    )

    ingredient: Mapped["Ingredient"] = relationship(
        "Ingredient",
        back_populates="bom_items",
        lazy="selectin",
        doc="Ingrédient utilisé dans cette BOM.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def total_cost(self) -> float:
        """Retourne le coût total de cet ingrédient (quantité × coût × (1 + perte))."""
        try:
            unit_cost = float(getattr(self.ingredient, "cost", 0.0) or 0.0)
            qty = float(self.quantity or 0.0)
            waste = float(self.wastage_rate or 0.0) / 100.0
            return round(unit_cost * qty * (1 + waste), 2)
        except Exception:
            return 0.0

    def as_dict(self) -> dict:
        """Représentation sérialisée pour API / dashboard."""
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
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<BOMItem(id={self.id}, bom_id={self.bom_id}, "
            f"ingredient_id={self.ingredient_id}, qty={self.quantity}, "
            f"wastage={self.wastage_rate}%)>"
        )
