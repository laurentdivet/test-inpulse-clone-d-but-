# -*- coding: utf-8 -*-
"""
============================================================
Modèle : ForecastDetail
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
        # Empêche les doublons sur (forecast, store, produit, date)
        sa.UniqueConstraint(
            "forecast_id", "store_id", "menu_item_id", "forecast_date",
            name="uq_forecastdetail_unique_key",
        ),
        sa.Index("ix_forecastdetail_store_date", "store_id", "forecast_date"),
        sa.Index("ix_forecastdetail_item_date", "menu_item_id", "forecast_date"),
        {"extend_existing": True},  # ✅ empêche les conflits lors de réimportations multiples
    )

    # ============================================================
    # 🧱 Colonnes principales
    # ============================================================
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du détail de prévision",
    )

    # --- Lien vers la prévision agrégée (SalesForecast) ---
    forecast_id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("sales_forecasts.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Prévision agrégée à laquelle ce détail est rattaché",
    )

    # --- Lien vers le point de vente (Store) ---
    store_id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Magasin concerné par la prévision",
    )

    # --- Lien vers le produit (MenuItem) ---
    menu_item_id: Mapped[int | None] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("menu_items.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Produit concerné par la prévision",
    )

    # --- Date de la prévision ---
    forecast_date: Mapped[_date] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date à laquelle la prévision s’applique",
    )

    # ============================================================
    # 📈 Données de prévision et mesures
    # ============================================================
    predicted_qty: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Quantité prévisionnelle (unités)",
    )

    predicted_revenue: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Chiffre d’affaires prévisionnel estimé (€ TTC)",
    )

    actual_qty: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Quantité réelle observée (si disponible)",
    )

    forecast_horizon: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("7"),
        comment="Horizon de prévision (en jours, ex : 1, 7, 14, 30)",
    )

    model_version: Mapped[str | None] = mapped_column(
        sa.String(50),
        nullable=True,
        server_default=text("'xgb_v1'"),
        comment="Version du modèle ML utilisé (ex : xgb_v1, prophet_v2)",
    )

    confidence: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Indice de confiance de la prédiction (0 – 1)",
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
    # 🧮 Méthodes utilitaires
    # ============================================================
    def compute_metrics(self) -> None:
        """Calcule MAE, RMSE et MAPE si la quantité réelle est connue."""
        if self.actual_qty is None or self.predicted_qty is None:
            self.mae = self.rmse = self.mape = None
            return

        try:
            error = float(self.actual_qty) - float(self.predicted_qty)
            self.mae = round(abs(error), 3)
            self.rmse = round(abs(error), 3)
            self.mape = (
                round(abs(error) / self.actual_qty * 100, 2)
                if self.actual_qty > 0
                else None
            )
        except Exception as e:
            print(f"[WARN] ForecastDetail.compute_metrics() : {e}")
            self.mae = self.rmse = self.mape = None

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
            "predicted_qty": self.predicted_qty,
            "predicted_revenue": self.predicted_revenue,
            "actual_qty": self.actual_qty,
            "forecast_horizon": self.forecast_horizon,
            "model_version": self.model_version,
            "confidence": self.confidence,
            "mae": self.mae,
            "rmse": self.rmse,
            "mape": self.mape,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<ForecastDetail(id={self.id}, forecast_id={self.forecast_id}, "
            f"store_id={self.store_id}, menu_item_id={self.menu_item_id}, "
            f"date={self.forecast_date}, qty={self.predicted_qty})>"
        )
