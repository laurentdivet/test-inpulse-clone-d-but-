#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : OrderItem (version stable harmonisée ✅)
------------------------------------------------------------
Représente une ligne de commande :
 - liée à une commande (Order)
 - liée à un produit vendable (MenuItem)
 - calcule automatiquement son total TTC
------------------------------------------------------------
✅ Aligné ORM ↔ MySQL
✅ Index et contraintes unifiés
✅ Compatible validate_schema.py & reset_database.py
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class OrderItem(Base):
    """
    Table : order_items
    -------------------
    Chaque ligne correspond à un produit du menu vendu dans une commande.
    """

    __tablename__ = "order_items"
    __module__ = "backend.models.order_item"  # ✅ corrigé (anciennement .order_items)

    __table_args__ = (
        # ✅ Évite les doublons du même produit dans une commande
        sa.UniqueConstraint("order_id", "menu_item_id", name="uq_orderitem_unique_pair"),
        # ✅ Paramètres MySQL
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
        comment="Identifiant unique de la ligne de commande",
    )

    order_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("orders.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Référence vers la commande (Order)",
    )

    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Produit commandé (MenuItem)",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Quantité commandée pour ce produit",
    )

    unit_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix unitaire TTC au moment de la commande",
    )

    total_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Montant total TTC (unit_price × quantity)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la ligne de commande",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    order: Mapped["Order"] = relationship(  # ✅ corrigé : Order (pas Orders)
        "Order",
        back_populates="order_items",
        lazy="selectin",
        doc="Commande (Order) à laquelle appartient cette ligne.",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="order_items",
        lazy="selectin",
        doc="Produit (MenuItem) associé à cette ligne.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def compute_total(self) -> float:
        """Recalcule le total TTC (prix unitaire × quantité)."""
        try:
            self.total_price = round(
                float(self.unit_price or 0.0) * int(self.quantity or 0), 2
            )
        except Exception:
            self.total_price = 0.0
        return self.total_price

    def as_dict(self) -> dict:
        """Retourne une représentation JSON complète de la ligne."""
        return {
            "id": self.id,
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "quantity": self.quantity,
            "unit_price": float(self.unit_price or 0.0),
            "total_price": float(self.total_price or 0.0),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<OrderItem(id={self.id}, order_id={self.order_id}, "
            f"menu_item_id={self.menu_item_id}, qty={self.quantity}, "
            f"unit_price={self.unit_price}, total_price={self.total_price})>"
        )
