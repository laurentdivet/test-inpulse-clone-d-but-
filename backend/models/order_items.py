#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : OrderItem (harmonisé DB)
------------------------------------------------------------
Représente une ligne d’article dans une commande client (Order).
Chaque ligne relie un produit (MenuItem) à une commande (Order).
Permet de calculer le total par ligne, utilisé ensuite pour le total de la commande.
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
    -------------------
    Lignes d’articles vendus dans une commande client.
    Chaque ligne relie une commande (Order) à un produit (MenuItem)
    et stocke la quantité, le prix unitaire et le total calculé.
    """

    __tablename__ = "order_items"
    __table_args__ = (
        sa.Index("ix_order_items_order_id", "order_id"),
        sa.Index("ix_order_items_menu_item_id", "menu_item_id"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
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
        comment="Référence de la commande client associée",
    )

    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Produit concerné (MenuItem)",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Quantité commandée pour cet article",
    )

    unit_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix unitaire du produit (au moment de la commande)",
    )

    total_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix total calculé (quantity × unit_price)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création de la ligne",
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
        doc="Produit associé à cette ligne de commande.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def compute_total(self) -> float:
        """Calcule et met à jour le total de la ligne (quantity × unit_price)."""
        try:
            q = float(self.quantity or 0)
            p = float(self.unit_price or 0)
            self.total_price = round(q * p, 2)
        except Exception:
            self.total_price = 0.0
        return self.total_price

    def as_dict(self) -> dict:
        """Retourne la ligne sous forme de dictionnaire lisible pour API / dashboard."""
        return {
            "id": self.id,
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "total_price": self.total_price,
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
            f"unit_price={self.unit_price}, total={self.total_price})>"
        )
