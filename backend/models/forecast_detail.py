#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=====================================================================
📈 Modèle : ForecastDetail (Délice’Go v10.9.2 FINAL)
---------------------------------------------------------------------
Granularité journalière / horaire des prévisions de ventes :

 - produit (MenuItem)
 - magasin (Store)
 - date + heure
 - volume prédit
 - revenu prédit
 - météo (température / condition)
 - confiance du modèle

Compatibilité totale SQLAlchemy 2.0 + MySQL 8 + Inpulse-AI Clone.
=====================================================================
"""

from __future__ import annotations

from datetime import datetime, date as date_type
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base

if TYPE_CHECKING:
    from backend.models.sales_forecast import SalesForecast
    from backend.models.menu_item import MenuItem
    from backend.models.store import Store


class ForecastDetail(Base):
    """
    Table : forecast_details
    -------------------------
    Détail d’une prévision (jour + heure + produit + magasin).
    """

    __tablename__ = "forecast_details"
    __module__ = "backend.models.forecast_detail"

    __table_args__ = (
        sa.UniqueConstraint(
            "sales_forecast_id",
            "menu_item_id",
            "store_id",
            "forecast_date",
            "hour",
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
    # Colonnes
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la ligne de détail de prévision",
    )

    sales_forecast_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "sales_forecasts.id",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        index=True,
        comment="Prévision agrégée par jour/période",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "menu_items.id",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        index=True,
        comment="Produit concerné par la prévision",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey(
            "stores.id",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        index=True,
        comment="Magasin concerné par la prévision",
    )

    forecast_date: Mapped[date_type] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Jour de la prévision",
    )

    hour: Mapped[int | None] = mapped_column(
        sa.SmallInteger(),
        nullable=True,
        comment="Heure de prévision (0–23), optionnelle",
    )

    predicted_qty: Mapped[float] = mapped_column(
        sa.Float(),
        nullable=False,
        server_default=text("0"),
        comment="Volume prédit (quantité)",
    )

    predicted_revenue: Mapped[float] = mapped_column(
        sa.Float(),
        nullable=False,
        server_default=text("0"),
        comment="Revenu prédit (€)",
    )

    avg_temperature: Mapped[float | None] = mapped_column(
        sa.Float(),
        nullable=True,
        comment="Température moyenne du jour",
    )

    temperature: Mapped[float | None] = mapped_column(
        sa.Float(),
        nullable=True,
        comment="Température horaire",
    )

    weather_condition: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Condition météo normalisée OpenWeather",
    )

    confidence: Mapped[float | None] = mapped_column(
        sa.Float(),
        nullable=True,
        server_default=text("0"),
        comment="Score de confiance du modèle (0–1)",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour",
    )

    # ============================================================
    # Relations ORM (SQLAlchemy 2.0)
    # ============================================================

    forecast: Mapped["SalesForecast"] = relationship(
        "SalesForecast",
        back_populates="forecast_details",
        lazy="selectin",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="forecast_details",
        lazy="selectin",
    )

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="forecast_details",
        lazy="selectin",
    )

    # ============================================================
    # Alias modernes
    # ============================================================

    @property
    def predicted_quantity(self) -> float:
        return float(self.predicted_qty or 0.0)

    @predicted_quantity.setter
    def predicted_quantity(self, value: float) -> None:
        self.predicted_qty = float(value)

    @property
    def date(self) -> date_type:
        return self.forecast_date

    @date.setter
    def date(self, value: date_type) -> None:
        self.forecast_date = value

    # ============================================================
    # Utils
    # ============================================================

    def compute_revenue(self, unit_price: float | None = None) -> float:
        """
        Calcule et met à jour le revenu prédit à partir du prix unitaire.
        Si unit_price est None, on tente d'utiliser menu_item.selling_price.
        """
        try:
            if unit_price is None and getattr(self.menu_item, "selling_price", None):
                unit_price = float(self.menu_item.selling_price)

            qty = float(self.predicted_qty or 0.0)
            unit = float(unit_price or 0.0)

            self.predicted_revenue = round(qty * unit, 2)
        except Exception:
            self.predicted_revenue = 0.0

        return self.predicted_revenue

    # ============================================================
    # JSON / API
    # ============================================================

    def as_dict(self) -> dict:
        fd = self.forecast_date.isoformat() if self.forecast_date else None
        return {
            "id": self.id,
            "sales_forecast_id": self.sales_forecast_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None)
            if self.menu_item else None,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None)
            if self.store else None,
            "forecast_date": fd,
            "date": fd,
            "hour": self.hour,
            "predicted_qty": float(self.predicted_qty or 0.0),
            "predicted_quantity": float(self.predicted_qty or 0.0),
            "predicted_revenue": float(self.predicted_revenue or 0.0),
            "avg_temperature": self.avg_temperature,
            "temperature": self.temperature,
            "weather_condition": self.weather_condition,
            "confidence": float(self.confidence or 0.0),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # Repr
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<ForecastDetail(id={self.id}, date={self.forecast_date}, hour={self.hour}, "
            f"menu_item_id={self.menu_item_id}, store_id={self.store_id}, "
            f"qty={self.predicted_qty}, revenue={self.predicted_revenue})>"
        )
