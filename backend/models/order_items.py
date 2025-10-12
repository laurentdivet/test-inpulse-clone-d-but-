#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : OrderItem (version stable harmonisée ✅)
------------------------------------------------------------
- Supprime les doublons d’index sur order_id / menu_item_id
- Conserve les contraintes et relations ORM
- Compatible avec reset_database.py
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class OrderItem(Base):
    """
    Table : order_items
    --------------------
    Représente un article (ligne) dans une commande client.
    Chaque OrderItem correspond à un produit du menu (MenuItem)
    commandé dans une commande (Order).
    """

    __tablename__ = "order_items"
    __table_args__ = (
        # ✅ Contrainte pour éviter les doublons de produit par commande
        sa.UniqueConstraint("order_id", "menu_item_id", name="uq_orderitem_unique_pair"),
        # ✅ Paramètres MySQL
        {
            "mysql_engine": "InnoDB",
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
        index=True,  # ✅ suffisant, pas besoin de Index() manuel
        comment="Commande associée (Order)",
    )

    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Produit du menu concerné (MenuItem)",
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
        comment="Prix unitaire au moment de la commande (€ TTC)",
    )

    total_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Montant total de la ligne (€ TTC)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création en base",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de la ligne",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="order_items",
        lazy="joined",
        doc="Commande à laquelle appartient cette ligne.",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="order_items",
        lazy="joined",
        doc="Produit du menu associé à cette ligne.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def compute_total(self) -> float:
        """Recalcule le total (prix unitaire × quantité)."""
        try:
            self.total_price = round(float(self.unit_price or 0.0) * int(self.quantity or 0), 2)
        except Exception:
            self.total_price = 0.0
        return self.total_price

    def as_dict(self) -> dict:
        """Représentation simplifiée pour API / dashboard."""
        return {
            "id": self.id,
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "total_price": self.total_price,
        }

    def __repr__(self) -> str:
        return (
            f"<OrderItem(id={self.id}, order_id={self.order_id}, "
            f"menu_item_id={self.menu_item_id}, quantity={self.quantity}, "
            f"unit_price={self.unit_price}, total_price={self.total_price})>"
        )
