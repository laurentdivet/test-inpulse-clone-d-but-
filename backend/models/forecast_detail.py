#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=====================================================================
📈 Modèle : ForecastDetail (Délice’Go v10.8 FULL Stable ✅)
---------------------------------------------------------------------
Détaille les prévisions de ventes pour un produit, un point de vente
et une date donnée, avec granularité jour/heure.

Schéma DB attendu (MySQL) :
- forecast_date (DATE)
- predicted_qty (FLOAT)
- predicted_revenue (FLOAT)
- avg_temperature (FLOAT, NULL)
- temperature (FLOAT, NULL)  # legacy éventuel
- weather_condition (VARCHAR(50), NULL)
- confidence (FLOAT, NULL)

Compatibilité ascendante Python :
- .predicted_quantity (property) ↔ .predicted_qty
- .date (property) ↔ .forecast_date
- as_dict() expose "forecast_date" et "date" (alias)
=====================================================================
"""

from __future__ import annotations
from datetime import datetime, date as date_type
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class ForecastDetail(Base):
    """
    Table : forecast_details
    -------------------------
    Détails journaliers / horaires des prévisions de ventes.
    """

    __tablename__ = "forecast_details"
    __module__ = "backend.models.forecast_detail"

    __table_args__ = (
        sa.UniqueConstraint(
            "sales_forecast_id", "menu_item_id", "store_id", "forecast_date",
            name="uq_forecastdetail_unique_key",
        ),
        sa.Index("ix_forecastdetail_forecast_date", "forecast_date"),
        sa.Index("ix_forecastdetail_menu_item_id", "menu_item_id"),
        sa.Index("ix_forecastdetail_store_id", "store_id"),
        sa.Index("ix_forecastdetail_sales_forecast_id", "sales_forecast_id"),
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
        sa.ForeignKey("sales_forecasts.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Prévision agrégée correspondante (SalesForecast)",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Produit concerné (MenuItem)",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Point de vente concerné (Store)",
    )

    forecast_date: Mapped[date_type] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date de la prévision (jour)",
    )

    hour: Mapped[int | None] = mapped_column(
        sa.SmallInteger,
        nullable=True,
        comment="Heure (0–23) si la prévision est horaire",
    )

    # ⚠️ Aligné sur la DB : colonne SQL = predicted_qty
    predicted_qty: Mapped[float] = mapped_column(
        "predicted_qty",
        sa.Float,
        nullable=False,
        server_default=text("0"),
        comment="Quantité prévisionnelle (unités)",
    )

    predicted_revenue: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0"),
        comment="Chiffre d’affaires prévisionnel (€)",
    )

    avg_temperature: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Température moyenne du jour (°C)",
    )

    temperature: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Température (legacy – utiliser avg_temperature si disponible)",
    )

    weather_condition: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Condition météo dominante (ex: ensoleillé, pluie...)",
    )

    confidence: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        server_default=text("0"),
        comment="Niveau de confiance (0.0 → 1.0)",
    )

    # ============================================================
    # 🕓 Métadonnées
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création du détail de prévision",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour du détail de prévision",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    forecast: Mapped["SalesForecast"] = relationship(
        "SalesForecast",
        back_populates="forecast_details",
        lazy="selectin",
        doc="Prévision agrégée associée à ce détail (SalesForecast).",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="forecast_details",
        lazy="selectin",
        doc="Produit concerné par cette prévision détaillée (MenuItem).",
    )

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="forecast_details",
        lazy="selectin",
        doc="Point de vente concerné par cette prévision détaillée (Store).",
    )

    # ============================================================
    # 🧩 Compatibilité ascendante (propriétés)
    # ============================================================

    @property
    def predicted_quantity(self) -> float:
        """Alias Python → compat ascendante vers predicted_qty."""
        return float(self.predicted_qty or 0.0)

    @predicted_quantity.setter
    def predicted_quantity(self, value: float) -> None:
        self.predicted_qty = float(value or 0.0)

    @property
    def date(self) -> date_type:
        """Alias pour compatibilité : mappe .date sur .forecast_date"""
        return self.forecast_date

    @date.setter
    def date(self, value: date_type) -> None:
        self.forecast_date = value

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    def compute_revenue(self, unit_price: float | None = None) -> float:
        """Calcule et met à jour le chiffre d’affaires prévisionnel."""
        try:
            if unit_price is None and getattr(self.menu_item, "selling_price", None):
                unit_price = float(self.menu_item.selling_price or 0.0)
            self.predicted_revenue = round(
                float(self.predicted_qty or 0.0) * float(unit_price or 0.0), 2
            )
        except Exception:
            self.predicted_revenue = 0.0
        return self.predicted_revenue

    def as_dict(self) -> dict:
        """Retourne une version sérialisable pour API / dashboard (avec alias)."""
        fd = self.forecast_date.isoformat() if self.forecast_date else None
        return {
            "id": self.id,
            "sales_forecast_id": self.sales_forecast_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "forecast_date": fd,
            "date": fd,  # alias
            "hour": self.hour,
            "predicted_qty": float(self.predicted_qty or 0.0),
            "predicted_quantity": float(self.predicted_qty or 0.0),  # alias
            "predicted_revenue": float(self.predicted_revenue or 0.0),
            "avg_temperature": self.avg_temperature,
            "temperature": self.temperature,
            "weather_condition": self.weather_condition,
            "confidence": float(self.confidence or 0.0),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        """Affichage lisible pour debugging."""
        return (
            f"<ForecastDetail(id={self.id}, forecast_date={self.forecast_date}, "
            f"menu_item_id={self.menu_item_id}, store_id={self.store_id}, "
            f"qty={self.predicted_qty}, revenue={self.predicted_revenue})>"
        )
