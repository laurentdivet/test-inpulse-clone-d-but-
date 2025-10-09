#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : SalesForecast (harmonisé DB)
------------------------------------------------------------
Prévision agrégée générée automatiquement par le pipeline ML.
Chaque enregistrement représente une prévision globale sur
une date donnée, pour un produit (MenuItem) et, éventuellement,
un point de vente (Store).

Les lignes détaillées (jour × magasin × produit) sont stockées
dans ForecastDetail.

Chaque prévision peut être reliée à un PipelineRun pour audit
et traçabilité complète.
============================================================
"""

from __future__ import annotations
from datetime import date as _date, datetime
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text

from backend.db import Base
from backend.models.pipeline_run import PipelineRun  # ✅ FK reconnue pour Alembic


class SalesForecast(Base):
    """
    Table : sales_forecasts
    -----------------------
    Contient les prévisions agrégées (date + produit + store),
    issues du pipeline ML.
    """

    __tablename__ = "sales_forecasts"
    __table_args__ = (
        sa.UniqueConstraint(
            "date", "menu_item_id", "store_id",
            name="uq_salesforecast_unique_key",
        ),
        sa.Index("ix_salesforecast_store_date", "store_id", "date"),
        sa.Index("ix_salesforecast_item_date", "menu_item_id", "date"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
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
    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Produit (MenuItem) concerné par la prévision",
    )

    # --- Point de vente concerné ---
    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Point de vente associé à la prévision (optionnel)",
    )

    # --- Lien vers le pipeline run (audit & traçabilité) ---
    pipeline_run_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("pipeline_runs.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Run du pipeline ayant généré cette prévision (nullable si import manuel)",
    )

    # --- Données temporelles ---
    date: Mapped[_date] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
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
        server_default=text("0.0"),
        comment="Volume total prédit des ventes (quantité)",
    )

    predicted_revenue: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Chiffre d’affaires prévisionnel (€ TTC)",
    )

    confidence_interval: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Intervalle de confiance de la prévision (±)",
    )

    model_version: Mapped[str | None] = mapped_column(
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
    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="sales_forecasts",
        lazy="joined",
        doc="Produit (MenuItem) auquel cette prévision est associée.",
    )

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="forecasts",
        lazy="joined",
        doc="Point de vente (Store) associé à la prévision (facultatif).",
    )

    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="forecast",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Détails de la prévision (par jour, produit et magasin).",
    )

    pipeline_run: Mapped["PipelineRun"] = relationship(
        "PipelineRun",
        back_populates="sales_forecasts",
        lazy="joined",
        doc="Run du pipeline ayant généré cette prévision.",
    )

    # ============================================================
    # 🧮 Méthodes utilitaires
    # ============================================================
    def update_from_details(self) -> None:
        """Met à jour les champs agrégés à partir des ForecastDetail liés."""
        details = self.forecast_details or []
        if not details:
            self.predicted_qty = 0.0
            self.predicted_revenue = None
            self.forecast_horizon = 0
            return

        try:
            total_qty = 0.0
            total_rev = 0.0
            have_price = False

            for fd in details:
                qty = float(getattr(fd, "predicted_qty", 0.0) or 0.0)
                total_qty += qty

                mi = getattr(fd, "menu_item", None)
                unit_price = getattr(mi, "selling_price", None) if mi else None
                if unit_price is not None:
                    have_price = True
                    total_rev += qty * float(unit_price)

            dates = {getattr(fd, "forecast_date", None) for fd in details}
            dates.discard(None)

            self.predicted_qty = round(total_qty, 2)
            self.predicted_revenue = round(total_rev, 2) if have_price else None
            self.forecast_horizon = len(dates)

        except Exception as e:
            print(f"[WARN] SalesForecast.update_from_details() : {e}")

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

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<SalesForecast(id={self.id}, menu_item_id={self.menu_item_id}, "
            f"store_id={self.store_id}, date={self.date}, "
            f"predicted_qty={self.predicted_qty}, "
            f"horizon={self.forecast_horizon}, model='{self.model_version}')>"
        )
