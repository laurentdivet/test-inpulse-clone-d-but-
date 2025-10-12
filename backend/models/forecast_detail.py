#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Modèle : ForecastDetail
------------------------------------------------------------
Détail journalier des prévisions de ventes par produit et
par point de vente, lié à une prévision agrégée (SalesForecast).
============================================================
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text
from datetime import date, datetime
from backend.db import Base


class ForecastDetail(Base):
    __tablename__ = "forecast_details"
    __table_args__ = (
        sa.UniqueConstraint(
            "forecast_id", "store_id", "menu_item_id", "forecast_date",
            name="uq_forecastdetail_unique_key"
        ),
        sa.Index("ix_forecastdetail_store_date", "store_id", "forecast_date"),
        sa.Index("ix_forecastdetail_menu_item_date", "menu_item_id", "forecast_date"),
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

    forecast_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("sales_forecasts.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="ID de la prévision agrégée parente (SalesForecast)",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Point de vente concerné par la prévision",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Produit concerné (MenuItem)",
    )

    forecast_date: Mapped[date] = mapped_column(
        sa.Date,
        nullable=False,
        comment="Date de prévision (jour)",
    )

    predicted_qty: Mapped[float] = mapped_column(
        sa.Float(precision=10),
        nullable=False,
        server_default=text("0"),
        comment="Quantité prévue pour cette journée",
    )

    predicted_revenue: Mapped[float] = mapped_column(
        sa.Float(precision=10),
        nullable=False,
        server_default=text("0"),
        comment="Chiffre d’affaires prévisionnel pour cette journée (€ TTC)",
    )

    confidence_interval: Mapped[float | None] = mapped_column(
        sa.Float(precision=10),
        nullable=True,
        comment="Intervalle de confiance de la prévision (±)",
    )

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la prévision",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de la prévision",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    sales_forecast = relationship(
        "SalesForecast",
        back_populates="forecast_details",
        lazy="selectin",
        doc="Prévision agrégée à laquelle ce détail appartient.",
    )

    store = relationship(
        "Store",
        back_populates="forecast_details",
        lazy="selectin",
        doc="Point de vente associé à ce détail de prévision.",
    )

    # ✅ Corrigé : relation unidirectionnelle (pas de back_populates pour éviter le conflit)
    menu_item = relationship(
        "MenuItem",
        lazy="selectin",
        doc="Produit (MenuItem) associé à ce détail (relation unidirectionnelle).",
    )

    # ============================================================
    # 🧮 Méthodes utilitaires
    # ============================================================

    def as_dict(self):
        return {
            "id": self.id,
            "forecast_id": self.forecast_id,
            "store_id": self.store_id,
            "menu_item_id": self.menu_item_id,
            "forecast_date": self.forecast_date.isoformat(),
            "predicted_qty": self.predicted_qty,
            "predicted_revenue": self.predicted_revenue,
            "confidence_interval": self.confidence_interval,
        }

    def __repr__(self):
        return (
            f"<ForecastDetail(id={self.id}, forecast_id={self.forecast_id}, "
            f"menu_item_id={self.menu_item_id}, store_id={self.store_id}, "
            f"forecast_date={self.forecast_date}, qty={self.predicted_qty})>"
        )
