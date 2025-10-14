#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Modèle : CustomerOrderItem (client → produits commandés)
------------------------------------------------------------
Représente le détail d’une commande client (frontend public).

Chaque ligne relie :
 - une commande client (`customer_orders`)
 - un produit du menu (`menu_items`)
avec une quantité, un prix unitaire et un total ligne.

Contraintes réelles MySQL :
 - fk_customerorderitem_order → customer_orders.id
 - fk_customerorderitem_menu  → menu_items.id
============================================================
"""

from __future__ import annotations
from datetime import datetime
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class CustomerOrderItem(Base):
    """
    Table : customer_order_items
    ----------------------------
    Détail d’une commande client : un produit, sa quantité, son prix et son total.
    """

    __tablename__ = "customer_order_items"
    __module__ = "backend.models.customer_order_item"

    __table_args__ = (
        # 🔗 Contraintes de clé étrangère
        sa.ForeignKeyConstraint(
            ["order_id"], ["customer_orders.id"],
            name="fk_customerorderitem_order",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["menu_item_id"], ["menu_items.id"],
            name="fk_customerorderitem_menu",
            ondelete="CASCADE",
        ),

        # 📌 Index d’optimisation (manquants corrigés)
        sa.Index("ix_customerorderitem_order", "order_id"),
        sa.Index("ix_customerorderitem_menu", "menu_item_id"),

        # 🧱 Configuration MySQL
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
        comment="Identifiant unique de l’item de commande client",
    )

    order_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        nullable=False,
        comment="Référence vers la commande client (FK → customer_orders.id)",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        nullable=False,
        comment="Référence vers le produit commandé (FK → menu_items.id)",
    )

    quantity: Mapped[int] = mapped_column(
        mysql.INTEGER(unsigned=True),
        nullable=False,
        server_default=text("1"),
        comment="Quantité commandée de ce produit",
    )

    unit_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        comment="Prix unitaire TTC du produit au moment de la commande",
    )

    total_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0"),
        comment="Montant total TTC de cette ligne (qty × unit_price)",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date d’ajout de l’item dans la commande",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    order: Mapped["CustomerOrder"] = relationship(
        "CustomerOrder",
        back_populates="items",
        lazy="selectin",
        doc="Commande client à laquelle appartient cet item.",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="customer_order_items",
        lazy="selectin",
        doc="Produit commandé associé à cet item.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def compute_total(self) -> float:
        """Recalcule le total de la ligne."""
        try:
            return round((self.quantity or 0) * (self.unit_price or 0.0), 2)
        except Exception:
            return 0.0

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================
    def as_dict(self) -> dict:
        """Retourne une représentation JSON complète de la ligne."""
        return {
            "id": self.id,
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "quantity": self.quantity,
            "unit_price": float(self.unit_price or 0.0),
            "total_price": float(self.total_price or 0.0),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        """Affichage lisible dans les logs et la console."""
        return (
            f"<CustomerOrderItem(id={self.id}, order_id={self.order_id}, "
            f"menu_item_id={self.menu_item_id}, qty={self.quantity}, total={self.total_price})>"
        )
