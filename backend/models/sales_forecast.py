#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📈 Modèle : SalesForecast (harmonisé DB)
------------------------------------------------------------
Prévision agrégée générée automatiquement par le pipeline ML.
Chaque enregistrement représente une prévision globale sur
une date donnée, pour un produit (MenuItem) et, éventuellement,
un point de vente (Store), avec traçabilité vers PipelineRun.
============================================================
"""

from __future__ import annotations
from typing import Optional, List
from datetime import date as _date, datetime

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship, backref
from sqlalchemy.sql import func, text

from backend.db import Base


class SalesForecast(Base):
    """
    Table : sales_forecasts
    -----------------------
    Contient les prévisions agrégées (date + produit + store),
    issues du pipeline ML, avec lien optionnel vers PipelineRun.
    """

    __tablename__ = "sales_forecasts"
    __module__ = "backend.models.sales_forecast"
    __table_args__ = (
        # Index présents en base (doivent matcher exactement)
        sa.Index("ix_salesforecast_store_date", "store_id", "date"),
        sa.Index("ix_salesforecast_item_date", "menu_item_id", "date"),
        sa.Index("ix_sales_forecasts_menu_item_id", "menu_item_id"),
        sa.Index("ix_sales_forecasts_date", "date"),
        sa.Index("ix_sales_forecasts_store_id", "store_id"),
        sa.Index("ix_sales_forecasts_pipeline_run_id", "pipeline_run_id"),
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
        comment="Identifiant unique de la prévision agrégée",
    )

    # --- Produit concerné ---
    menu_item_id: Mapped[Optional[int]] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Produit (MenuItem) concerné par la prévision",
    )

    # --- Point de vente concerné ---
    store_id: Mapped[Optional[int]] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Point de vente associé à la prévision (optionnel)",
    )

    # --- Lien vers le pipeline run (audit & traçabilité) ---
    pipeline_run_id: Mapped[Optional[int]] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("pipeline_runs.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Run du pipeline ayant généré cette prévision (nullable si import manuel)",
    )

    # --- Données temporelles ---
    date: Mapped[_date] = mapped_column(
        sa.Date,
        nullable=False,
        comment="Date prévue (jour de vente future)",
    )

    forecast_horizon: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("7"),
        comment="Horizon de prévision en jours (ex: 1, 7, 15, 30)",
    )

    # --- Valeurs prédictives agrégées ---
    predicted_qty: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0"),
        comment="Volume total prédit des ventes (quantité)",
    )

    predicted_revenue: Mapped[Optional[float]] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Chiffre d’affaires prévisionnel (€ TTC)",
    )

    confidence_interval: Mapped[Optional[float]] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Intervalle de confiance de la prévision (±)",
    )

    model_version: Mapped[Optional[str]] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        server_default=text("'xgb_v1'"),
        comment="Version du modèle ML utilisé (ex: xgb_v1, prophet_v2, etc.)",
    )

    # --- Métadonnées ---
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création de la prévision",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour de la prévision",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    # backref crée l’attribut côté MenuItem/Store s’il n’existe pas déjà,
    # évitant de dépendre d’un nom exact existant.
    menu_item = relationship(
        "MenuItem",
        backref=backref("sales_forecasts", lazy="selectin"),
        lazy="joined",
        doc="Produit (MenuItem) auquel cette prévision est associée.",
    )

    store = relationship(
        "Store",
        backref=backref("sales_forecasts", lazy="selectin"),
        lazy="joined",
        doc="Point de vente (Store) associé à la prévision (facultatif).",
    )

    forecast_details: Mapped[List["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="sales_forecast",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Détails de la prévision (par jour, produit et magasin).",
    )

    pipeline_run = relationship(
        "PipelineRun",
        back_populates="sales_forecasts",
        lazy="joined",
        doc="Run du pipeline ayant généré cette prévision.",
    )

    # ============================================================
    # 🧮 Méthodes utilitaires
    # ============================================================

    def as_dict(self) -> dict:
        """Retourne une version sérialisable (API / dashboard)."""
        return {
            "id": self.id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "pipeline_run_id": self.pipeline_run_id,
            "date": self.date.isoformat() if self.date else None,
            "predicted_qty": self.predicted_qty,
            "predicted_revenue": self.predicted_revenue,
            "confidence_interval": self.confidence_interval,
            "forecast_horizon": self.forecast_horizon,
            "model_version": self.model_version,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<SalesForecast(id={self.id}, menu_item_id={self.menu_item_id}, "
            f"store_id={self.store_id}, date={self.date}, "
            f"predicted_qty={self.predicted_qty}, "
            f"horizon={self.forecast_horizon}, model='{self.model_version}')>"
        )
