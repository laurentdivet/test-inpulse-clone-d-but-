#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📈 Modèle : SalesForecast (harmonisé DB + compat seed ✅)
------------------------------------------------------------
Prévision agrégée générée automatiquement par le pipeline ML.
Chaque enregistrement représente une prévision globale sur
une date donnée, pour un produit (MenuItem) et, éventuellement,
un point de vente (Store), avec traçabilité vers PipelineRun.
------------------------------------------------------------
✅ Champs adaptés : forecast_date & horizon_days (compat seed)
============================================================
"""

from __future__ import annotations
from typing import Optional, List, Dict, Any
from datetime import date as _date, datetime

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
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
        sa.UniqueConstraint(
            "menu_item_id", "store_id", "forecast_date",
            name="uq_salesforecast_unique_key"
        ),
        sa.Index("ix_salesforecast_store_date", "store_id", "forecast_date"),
        sa.Index("ix_salesforecast_item_date", "menu_item_id", "forecast_date"),
        sa.Index("ix_salesforecast_menu_item_id", "menu_item_id"),
        sa.Index("ix_salesforecast_date", "forecast_date"),
        sa.Index("ix_salesforecast_store_id", "store_id"),
        sa.Index("ix_salesforecast_pipeline_run_id", "pipeline_run_id"),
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

    # --- Lien vers le pipeline run ---
    pipeline_run_id: Mapped[Optional[int]] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("pipeline_runs.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Run du pipeline ayant généré cette prévision (nullable si import manuel)",
    )

    # --- Données temporelles ---
    forecast_date: Mapped[_date] = mapped_column(
        sa.Date,
        nullable=False,
        comment="Date prévue (jour de vente future ou d’exécution de la prévision)",
    )

    horizon_days: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("7"),
        comment="Horizon de prévision en jours (ex: 1, 7, 15, 30)",
    )

    # --- Valeurs prédictives agrégées ---
    predicted_qty: Mapped[float] = mapped_column(
        sa.Float(precision=10),
        nullable=False,
        server_default=text("0"),
        comment="Volume total prédit des ventes (quantité)",
    )

    predicted_revenue: Mapped[Optional[float]] = mapped_column(
        sa.Float(precision=10),
        nullable=True,
        comment="Chiffre d’affaires prévisionnel (€ TTC)",
    )

    confidence_interval: Mapped[Optional[float]] = mapped_column(
        sa.Float(precision=10),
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

    menu_item = relationship(
        "MenuItem",
        back_populates="sales_forecasts",
        lazy="joined",
        doc="Produit (MenuItem) auquel cette prévision est associée.",
    )

    store = relationship(
        "Store",
        back_populates="sales_forecasts",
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
        lazy="selectin",
        doc="Run du pipeline ayant généré cette prévision (relation unidirectionnelle).",
    )

    # ============================================================
    # 🧮 Méthodes utilitaires
    # ============================================================

    def update_from_details(self) -> None:
        """Met à jour les valeurs agrégées à partir des ForecastDetail liés."""
        if not self.forecast_details:
            self.predicted_qty = 0.0
            self.predicted_revenue = 0.0
            self.horizon_days = 0
            return

        self.predicted_qty = sum(d.predicted_qty or 0 for d in self.forecast_details)
        self.predicted_revenue = sum(d.predicted_revenue or 0 for d in self.forecast_details)
        self.horizon_days = len(self.forecast_details)

    def as_dict(self) -> Dict[str, Any]:
        """Retourne une version sérialisable (API / dashboard)."""
        return {
            "id": self.id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "pipeline_run_id": self.pipeline_run_id,
            "forecast_date": self.forecast_date.isoformat() if self.forecast_date else None,
            "predicted_qty": self.predicted_qty,
            "predicted_revenue": self.predicted_revenue,
            "confidence_interval": self.confidence_interval,
            "horizon_days": self.horizon_days,
            "model_version": self.model_version,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        """Affichage lisible dans les logs et tests."""
        return (
            f"<SalesForecast(id={self.id}, menu_item_id={self.menu_item_id}, "
            f"store_id={self.store_id}, date={self.forecast_date}, "
            f"predicted_qty={self.predicted_qty}, "
            f"horizon={self.horizon_days}, model='{self.model_version}')>"
        )
