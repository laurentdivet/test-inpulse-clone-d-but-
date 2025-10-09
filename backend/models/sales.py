#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : Sale (harmonisé DB)
------------------------------------------------------------
Représente une ligne de vente individuelle issue d’une commande client.
Permet le calcul du chiffre d’affaires, de la marge brute,
et alimente les prévisions de ventes et les dashboards.
============================================================
"""

from __future__ import annotations
from datetime import date
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import event
from backend.db import Base


class Sale(Base):
    """
    Table : sales
    --------------------
    Lignes de ventes associées à des commandes, produits et points de vente.
    """

    __tablename__ = "sales"
    __table_args__ = (
        sa.Index("ix_sales_sale_date", "sale_date"),
        sa.Index("ix_sales_store_id", "store_id"),
        sa.Index("ix_sales_menu_item_id", "menu_item_id"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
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

    order_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("orders.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Commande client associée à cette ligne de vente",
    )

    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Produit (MenuItem) vendu",
    )

    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Point de vente associé à la vente (magasin, vitrine, etc.)",
    )

    quantity: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("1"),
        comment="Quantité vendue",
    )

    revenue: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Chiffre d’affaires généré par cette ligne (€ TTC)",
    )

    gross_margin: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Marge brute calculée (revenu - coût recette)",
    )

    sale_date: Mapped[date] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date de la vente (utile pour les analyses temporelles)",
    )

    source_system: Mapped[str | None] = mapped_column(
        sa.String(100, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Système source (POS, API, import CSV...)",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création de la ligne de vente",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Horodatage de dernière mise à jour",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="sales",
        lazy="joined",
        doc="Commande liée à cette vente.",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="sales",
        lazy="joined",
        doc="Produit vendu dans cette ligne.",
    )

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="sales",
        lazy="joined",
        doc="Magasin ou vitrine associé à la vente.",
    )

    # ============================================================
    # ⚙️ Calculs et alias
    # ============================================================
    @property
    def total_price(self) -> float:
        """Alias pour compatibilité avec OrderItem.total_price."""
        return float(self.revenue or 0.0)

    @total_price.setter
    def total_price(self, value: float):
        """Permet d’affecter un total en utilisant l’alias `total_price`."""
        self.revenue = float(value or 0.0)

    def compute_margin(self, recipe_cost: float | None = None) -> None:
        """Calcule et met à jour la marge brute (revenu - coût recette)."""
        try:
            cost = float(recipe_cost or 0.0)
            self.gross_margin = round(float(self.revenue or 0.0) - cost, 2)
        except Exception:
            self.gross_margin = None

    def margin_rate(self, recipe_cost: float | None = None) -> float:
        """Retourne le taux de marge brute (%) pour cette ligne."""
        try:
            if not self.revenue or self.revenue <= 0:
                return 0.0
            margin = self.revenue - (recipe_cost or 0.0)
            return round((margin / self.revenue) * 100, 2)
        except Exception:
            return 0.0

    # ============================================================
    # 🧾 Sérialisation & affichage
    # ============================================================
    def as_dict(self) -> dict:
        """Retourne une version sérialisable pour API / dashboard."""
        return {
            "id": self.id,
            "order_id": self.order_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "quantity": self.quantity,
            "revenue": self.revenue,
            "gross_margin": self.gross_margin,
            "sale_date": self.sale_date.isoformat() if self.sale_date else None,
            "source_system": self.source_system,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<Sale(id={self.id}, order_id={self.order_id}, menu_item_id={self.menu_item_id}, "
            f"store_id={self.store_id}, qty={self.quantity}, revenue={self.revenue}, "
            f"margin={self.gross_margin}, sale_date={self.sale_date})>"
        )


# ============================================================
# 🧠 Événement SQLAlchemy : auto-remplissage de la date
# ============================================================
@event.listens_for(Sale, "before_insert")
def set_default_sale_date(mapper, connection, target):
    """
    Si la date de vente n’est pas fournie, on insère automatiquement la date du jour.
    Évite les erreurs d’intégrité lors des seeds, imports CSV ou prédictions.
    """
    if not target.sale_date:
        target.sale_date = date.today()
