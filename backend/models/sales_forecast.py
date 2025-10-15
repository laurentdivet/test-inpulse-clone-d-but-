#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Modèle : SalesForecast (v10.2 - cohérence ORM totale ✅)
------------------------------------------------------------
Prévisions de ventes agrégées par date, article et magasin.

Chaque ligne correspond à la prédiction d’un volume et d’un
chiffre d’affaires pour un couple (menu_item_id, store_id, date).

✅ Aligné ORM ↔ MySQL
✅ Index cohérents (date, item, store)
✅ Cohérence avec ForecastDetail, Store et MenuItem
============================================================
"""

from __future__ import annotations
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text

from backend.db import Base


class SalesForecast(Base):
    """
    Table : sales_forecasts
    -----------------------
    Contient les prévisions de ventes agrégées par produit, date et magasin.
    """

    __tablename__ = "sales_forecasts"
    __module__ = "backend.models.sales_forecast"

    __table_args__ = (
        sa.UniqueConstraint(
            "forecast_date", "menu_item_id", "store_id",
            name="uq_salesforecast_unique_key"
        ),
        sa.Index("ix_salesforecast_date", "forecast_date"),
        sa.Index("ix_salesforecast_menu_item", "menu_item_id"),
        sa.Index("ix_salesforecast_store", "store_id"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
            "extend_existing": True,
        },
    )

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la prévision",
    )

    forecast_date: Mapped[sa.Date] = mapped_column(
        sa.Date,
        nullable=False,
        comment="Date de la prévision (jour cible)",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Produit concerné par la prévision",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Magasin concerné par la prévision",
    )

    predicted_qty: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Quantité prédite (unités vendues)",
    )

    predicted_revenue: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Chiffre d’affaires prédit (€)",
    )

    model_version: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=False,
        server_default=text("'v1'"),
        comment="Version du modèle de prédiction utilisé",
    )

    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création de la prévision",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="sales_forecasts",  # ✅ cohérent avec menu_item.py
        lazy="selectin",
        doc="Produit concerné par la prévision.",
    )

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="sales_forecasts",  # ✅ cohérent avec store.py
        lazy="selectin",
        doc="Magasin concerné par la prévision.",
    )

    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="forecast",  # ✅ cohérent avec forecast_detail.py
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Détails journaliers liés à la prévision.",
    )

    # ============================================================
    # 🧮 Méthodes utilitaires
    # ============================================================
    def as_dict(self) -> dict:
        """Retourne une version sérialisable pour API/dashboard."""
        return {
            "id": self.id,
            "forecast_date": self.forecast_date.isoformat() if self.forecast_date else None,
            "menu_item_id": self.menu_item_id,
            "store_id": self.store_id,
            "predicted_qty": float(self.predicted_qty or 0.0),
            "predicted_revenue": float(self.predicted_revenue or 0.0),
            "model_version": self.model_version,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        """Affichage lisible pour logs et debugging."""
        return (
            f"<SalesForecast(id={self.id}, date={self.forecast_date}, "
            f"menu_item_id={self.menu_item_id}, store_id={self.store_id}, "
            f"qty={self.predicted_qty}, revenue={self.predicted_revenue})>"
        )
