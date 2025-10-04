"""
Modèle : ForecastDetail
Détail journalier des prévisions de ventes par produit.
Permet de tracer et comparer les prédictions issues du pipeline ML
(XGBoost, Prophet, etc.) avec les ventes réelles observées.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db import Base


class ForecastDetail(Base):
    __tablename__ = "forecast_details"

    # === Colonnes principales ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    date = sa.Column(sa.Date, nullable=False, index=True)

    # --- Lien vers la prévision agrégée (SalesForecast) ---
    sales_forecast_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("sales_forecasts.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )

    # --- Lien vers le produit (MenuItem) ---
    menu_item_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )

    # --- Données de prévision ---
    predicted_sales = sa.Column(sa.Float, nullable=False, server_default="0.0")
    actual_sales = sa.Column(sa.Float, nullable=True)
    forecast_horizon = sa.Column(sa.Integer, nullable=False, server_default="7")  # ex: 7, 15, 30 jours
    model_version = sa.Column(sa.String(50), nullable=True)

    # --- Indicateurs de performance ---
    mae = sa.Column(sa.Float, nullable=True, comment="Mean Absolute Error")
    rmse = sa.Column(sa.Float, nullable=True, comment="Root Mean Squared Error")
    mape = sa.Column(sa.Float, nullable=True, comment="Mean Absolute Percentage Error")

    # --- Métadonnées ---
    created_at = sa.Column(sa.DateTime, nullable=False, server_default=func.current_timestamp())
    updated_at = sa.Column(sa.DateTime, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # === Relations ===
    sales_forecast = relationship("SalesForecast", back_populates="forecast_details", lazy="joined")
    menu_item = relationship("MenuItem", back_populates="forecast_details", lazy="joined")

    # === Méthodes utilitaires ===
    def compute_metrics(self):
        """Calcule les indicateurs d’erreur de prévision si les ventes réelles sont disponibles."""
        if self.actual_sales is not None and self.predicted_sales is not None:
            error = self.actual_sales - self.predicted_sales
            self.mae = abs(error)
            self.rmse = round((error ** 2) ** 0.5, 3)
            if self.actual_sales > 0:
                self.mape = round(abs(error / self.actual_sales) * 100, 2)

    def as_dict(self):
        """Retourne un dictionnaire exploitable pour API ou dashboards."""
        return {
            "id": self.id,
            "date": self.date,
            "sales_forecast_id": self.sales_forecast_id,
            "menu_item_id": self.menu_item_id,
            "predicted_sales": self.predicted_sales,
            "actual_sales": self.actual_sales,
            "forecast_horizon": self.forecast_horizon,
            "model_version": self.model_version,
            "mae": self.mae,
            "rmse": self.rmse,
            "mape": self.mape,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    def __repr__(self):
        return (
            f"<ForecastDetail(menu_item_id={self.menu_item_id}, date={self.date}, "
            f"predicted={self.predicted_sales}, actual={self.actual_sales}, "
            f"horizon={self.forecast_horizon}, model='{self.model_version}')>"
        )
