#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=====================================================================
📈 Modèle : ForecastDetail (harmonisé DB + cohérence ORM totale ✅)
---------------------------------------------------------------------
Détaille les prévisions de ventes par jour, produit et point de vente.

Chaque ligne correspond à :
- un jour précis
- un menu_item (produit)
- un store (magasin)
- un lien vers la prévision agrégée (SalesForecast)

Relations :
- SalesForecast (forecast)
- MenuItem (menu_item)
- Store (store)
=====================================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class ForecastDetail(Base):
    """Détail journalier d'une prévision de vente."""

    __tablename__ = "forecast_details"
    __module__ = "backend.models.forecast_detail"

    __table_args__ = (
        sa.UniqueConstraint(
            "sales_forecast_id",
            "menu_item_id",
            "store_id",
            "forecast_date",
            name="uq_forecastdetail_unique_key",
        ),
        sa.Index("ix_forecastdetail_forecast_date", "forecast_date"),
        sa.Index("ix_forecastdetail_menu_item_id", "menu_item_id"),
        sa.Index("ix_forecastdetail_store_id", "store_id"),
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
        comment="Identifiant unique du détail de prévision",
    )

    sales_forecast_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("sales_forecasts.id", ondelete="CASCADE"),
        nullable=False,
        comment="FK vers la prévision agrégée",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE"),
        nullable=False,
        comment="FK vers le produit concerné",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE"),
        nullable=False,
        comment="FK vers le point de vente concerné",
    )

    forecast_date: Mapped[sa.Date] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date de la prévision (jour)",
    )

    predicted_quantity: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        default=0.0,
        comment="Quantité prévisionnelle de vente",
    )

    predicted_revenue: Mapped[float] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Chiffre d’affaires prévisionnel (auto-calculé)",
    )

    # ============================================================
    # 🕓 Métadonnées
    # ============================================================

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la ligne de prévision",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour du détail de prévision",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    # --- Vers la prévision agrégée ---
    forecast: Mapped["SalesForecast"] = relationship(
        "SalesForecast",
        back_populates="forecast_details",
        lazy="selectin",
    )

    # --- Vers le menu item (produit) ---
    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="forecast_details",
        lazy="selectin",
    )

    # --- Vers le store (point de vente) ---
    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="forecast_details",
        lazy="selectin",
    )

    # ============================================================
    # 🧮 Méthodes utilitaires
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une version sérialisable du détail de prévision."""
        return {
            "id": self.id,
            "sales_forecast_id": self.sales_forecast_id,
            "menu_item_id": self.menu_item_id,
            "store_id": self.store_id,
            "forecast_date": self.forecast_date.isoformat(),
            "predicted_quantity": float(self.predicted_quantity or 0),
            "predicted_revenue": float(self.predicted_revenue or 0),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<ForecastDetail(id={self.id}, date={self.forecast_date}, "
            f"menu_item_id={self.menu_item_id}, store_id={self.store_id}, "
            f"qty={self.predicted_quantity})>"
        )
