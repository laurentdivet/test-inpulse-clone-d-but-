#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : Sale (Délice’Go v10.3 Stable ✅)
------------------------------------------------------------
- Compatible seed_database_v3.py et update_costs.py
- Colonne total_cost 💰 (coût total de revient)
- Colonne sales_date (avec “s”) pour compatibilité Dash/pipeline
- Index et contraintes alignés avec MySQL
============================================================
"""

from __future__ import annotations

from decimal import Decimal
from typing import Optional

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text

from backend.db import Base


class Sale(Base):
    """
    Table : sales
    --------------------
    Enregistre une ligne de vente (item vendu).
    Liens :
      - Store (point de vente)
      - Order (commande d’origine, optionnelle)
      - MenuItem (produit vendu)
    """

    __tablename__ = "sales"
    __module__ = "backend.models.sale"

    __table_args__ = (
        # ⚠️ En MySQL, les NULL dans order_id ne bloquent pas l’unicité.
        sa.UniqueConstraint(
            "order_id",
            "menu_item_id",
            "sales_date",
            name="uq_sale_unique_key",
        ),
        sa.Index("ix_sales_store_id", "store_id"),
        sa.Index("ix_sales_menu_item_id", "menu_item_id"),
        sa.Index("ix_sales_order_id", "order_id"),
        sa.Index("ix_sales_sales_date", "sales_date"),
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
        comment="Identifiant unique de la vente",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Point de vente associé",
    )

    order_id: Mapped[Optional[int]] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("orders.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Commande associée (si applicable)",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Produit vendu (MenuItem)",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Quantité vendue",
    )

    unit_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(10, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Prix unitaire de vente (€ TTC)",
    )

    total_price: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Montant total de la vente (€ TTC)",
    )

    total_cost: Mapped[Decimal] = mapped_column(
        sa.Numeric(12, 2),
        nullable=False,
        server_default=text("0.00"),
        comment="Coût total de revient de la vente (€ HT estimé)",
    )

    # ⚠️ Colonne attendue par le pipeline/prepare_dataset
    sales_date: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de la vente",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="sales",
        lazy="selectin",
        passive_deletes=True,
        doc="Point de vente de la transaction.",
    )

    order: Mapped["Order | None"] = relationship(
        "Order",
        back_populates="sales",
        lazy="selectin",
        passive_deletes=True,
        doc="Commande associée (si vente issue d’une commande).",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="sales",
        lazy="selectin",
        passive_deletes=True,
        doc="Produit vendu.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> Decimal:
        """Calcule et met à jour total_price = unit_price × quantity."""
        try:
            total = Decimal(self.unit_price or 0) * Decimal(self.quantity or 0)
            self.total_price = total.quantize(Decimal("0.01"))
        except Exception:
            self.total_price = Decimal("0.00")
        return self.total_price

    def compute_cost(self, cost_price: Decimal | float | None) -> Decimal:
        """Calcule et met à jour total_cost = cost_price × quantity."""
        try:
            cp = Decimal(str(cost_price or 0))
            total = cp * Decimal(self.quantity or 0)
            self.total_cost = total.quantize(Decimal("0.01"))
        except Exception:
            self.total_cost = Decimal("0.00")
        return self.total_cost

    def compute_from_menu_item(self) -> tuple[Decimal, Decimal]:
        """
        Calcule total_price et total_cost à partir du MenuItem lié :
          - total_price = unit_price × quantity (ou menu_item.selling_price)
          - total_cost  = cost_price × quantity (ou recipe_cost)
        Renvoie (total_price, total_cost).
        """
        unit = Decimal(self.unit_price or 0)
        if unit == 0 and self.menu_item is not None:
            unit = Decimal(str(getattr(self.menu_item, "selling_price", 0.0) or 0.0))
        self.unit_price = unit.quantize(Decimal("0.01"))

        # Détermination du coût unitaire (recette ou prix direct)
        cost_unit = Decimal("0.00")
        if self.menu_item is not None:
            try:
                cost_unit = Decimal(str(self.menu_item.compute_recipe_cost()))
            except Exception:
                cost_unit = Decimal(str(getattr(self.menu_item, "cost_price", 0.0) or 0.0))

        return self.compute_total(), self.compute_cost(cost_unit)

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================

    def as_dict(self) -> dict:
        """Représentation simplifiée pour API / dashboard."""
        return {
            "id": self.id,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "quantity": int(self.quantity or 0),
            "unit_price": float(self.unit_price or 0.0),
            "total_price": float(self.total_price or 0.0),
            "total_cost": float(self.total_cost or 0.0),
            "sales_date": self.sales_date.isoformat() if self.sales_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<Sale(id={self.id}, store_id={self.store_id}, order_id={self.order_id}, "
            f"menu_item_id={self.menu_item_id}, qty={self.quantity}, "
            f"unit={self.unit_price}, total={self.total_price}, cost={self.total_cost})>"
        )
