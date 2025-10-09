#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Modèle : ForecastDetail (harmonisé DB)
------------------------------------------------------------
Détail journalier des prévisions de ventes par produit et
par point de vente.

Chaque enregistrement correspond à une prédiction spécifique
(jour + produit + magasin) issue du modèle de prévision,
et peut être comparé aux ventes réelles.

Relations :
- appartient à un SalesForecast (prévision agrégée)
- rattaché à un Store (magasin)
- lié à un MenuItem (produit)
============================================================
"""

from __future__ import annotations
from datetime import date as _date, datetime
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text
from backend.db import Base


class ForecastDetail(Base):
    __tablename__ = "forecast_details"
    __table_args__ = (
        # 🔐 Empêche les doublons sur la combinaison unique
        sa.UniqueConstraint(
            "forecast_id", "store_id", "menu_item_id", "forecast_date",
            name="uq_forecastdetail_unique_key",
        ),
        sa.Index("ix_forecastdetail_store_date", "store_id", "forecast_date"),
        sa.Index("ix_forecastdetail_item_date", "menu_item_id", "forecast_date"),
        {"mysql_engine": "InnoDB", "mysql_collate": "utf8mb4_unicode_ci"},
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
        index=True,
        comment="Prévision agrégée à laquelle ce détail est rattaché",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Magasin concerné par la prévision",
    )

    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Produit concerné par la prévision",
    )

    forecast_date: Mapped[_date] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date à laquelle la prévision s’applique",
    )

    # ============================================================
    # 📈 Données de prévision
    # ============================================================
    predicted_sales: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Volume prévisionnel de ventes (unités)",
    )

    actual_sales: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Volume de ventes réel observé (unités)",
    )

    predicted_revenue: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Chiffre d’affaires prévisionnel estimé (€ TTC)",
    )

    forecast_horizon: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("7"),
        comment="Horizon de prévision (en jours, ex : 1, 7, 14, 30)",
    )

    model_version: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        server_default=text("'xgb_v1'"),
        comment="Version du modèle ML utilisé (ex : xgb_v1, prophet_v2)",
    )

    confidence: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Indice de confiance de la prédiction (0 à 1)",
    )

    # ============================================================
    # 📊 Indicateurs de performance
    # ============================================================
    mae: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Mean Absolute Error (MAE)",
    )

    rmse: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Root Mean Squared Error (RMSE)",
    )

    mape: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Mean Absolute Percentage Error (MAPE)",
    )

    # ============================================================
    # 🕓 Métadonnées
    # ============================================================
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création du détail de prévision",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour du détail",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================
    forecast: Mapped["SalesForecast"] = relationship(
        "SalesForecast",
        back_populates="forecast_details",
        lazy="joined",
        doc="Prévision agrégée à laquelle ce détail appartient.",
    )

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="forecast_details",
        lazy="joined",
        doc="Magasin associé à ce détail de prévision.",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="forecast_details",
        lazy="joined",
        doc="Produit concerné par la prévision journalière.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================
    def compute_metrics(self) -> None:
        """Calcule MAE, RMSE et MAPE si la vente réelle est connue."""
        if self.actual_sales is None or self.predicted_sales is None:
            self.mae = self.rmse = self.mape = None
            return

        try:
            error = float(self.actual_sales) - float(self.predicted_sales)
            self.mae = round(abs(error), 3)
            self.rmse = round((error**2) ** 0.5, 3)
            self.mape = (
                round(abs(error) / self.actual_sales * 100, 2)
                if self.actual_sales > 0
                else None
            )
        except Exception as e:
            print(f"[WARN] ForecastDetail.compute_metrics() : {e}")
            self.mae = self.rmse = self.mape = None

    # ============================================================
    # 🧮 Sérialisation
    # ============================================================
    def as_dict(self) -> dict:
        """Retourne une version sérialisable pour API / Dashboard."""
        return {
            "id": self.id,
            "forecast_id": self.forecast_id,
            "forecast_date": self.forecast_date.isoformat() if self.forecast_date else None,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "predicted_sales": self.predicted_sales,
            "actual_sales": self.actual_sales,
            "predicted_revenue": self.predicted_revenue,
            "forecast_horizon": self.forecast_horizon,
            "model_version": self.model_version,
            "confidence": self.confidence,
            "mae": self.mae,
            "rmse": self.rmse,
            "mape": self.mape,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================
    def __repr__(self) -> str:
        return (
            f"<ForecastDetail(id={self.id}, forecast_id={self.forecast_id}, "
            f"store_id={self.store_id}, menu_item_id={self.menu_item_id}, "
            f"date={self.forecast_date}, predicted_sales={self.predicted_sales})>"
        )
