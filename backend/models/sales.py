#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📦 Modèle : Sale (version stable harmonisée ✅)
------------------------------------------------------------
- Corrigé pour correspondre au seed et au pipeline existants
- Colonne : sales_date (avec “s”)
- Cohérence ORM + cohérence avec reset_database.py
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class Sale(Base):
    """
    Table : sales
    --------------------
    Enregistre une vente unitaire (produit vendu dans une commande).
    Chaque ligne correspond à un item commandé, lié à :
    - un produit (MenuItem)
    - une commande (Order)
    - un point de vente (Store)
    """

    __tablename__ = "sales"
    __module__ = "backend.models.sales"
    __table_args__ = (
        sa.UniqueConstraint("order_id", "menu_item_id", "sales_date", name="uq_sale_unique_key"),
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
        comment="Identifiant unique de la vente",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Point de vente associé",
    )

    order_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("orders.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Commande associée à la vente (si applicable)",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Produit vendu (MenuItem)",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Quantité vendue",
    )

    unit_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Prix unitaire de vente (€ TTC)",
    )

    total_price: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Montant total de la vente (€ TTC)",
    )

    sales_date: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        index=True,
        server_default=func.current_timestamp(),
        comment="Date et heure de la vente",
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
        comment="Dernière mise à jour de la vente",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="sales",
        lazy="joined",
        doc="Point de vente associé à la vente.",
    )

    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="sales",
        lazy="joined",
        doc="Commande associée (si la vente provient d’une commande).",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="sales",
        lazy="joined",
        doc="Produit du menu correspondant à la vente.",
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
            "store_id": self.store_id,
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "total_price": self.total_price,
            "sales_date": self.sales_date.isoformat() if self.sales_date else None,
        }

    def __repr__(self) -> str:
        return (
            f"<Sale(id={self.id}, store_id={self.store_id}, order_id={self.order_id}, "
            f"menu_item_id={self.menu_item_id}, qty={self.quantity}, total={self.total_price})>"
        )
