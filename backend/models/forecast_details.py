"""
Modèle : ForecastDetail
----------------------------------------
Représente le détail journalier des prévisions de ventes par produit.
Chaque enregistrement correspond à une prédiction spécifique (jour + produit)
issue du modèle de prévision (XGBoost, Prophet, etc.).
Permet également de comparer les prévisions aux ventes réelles.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db import Base


class ForecastDetail(Base):
    __tablename__ = "forecast_details"

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique du détail de prévision",
    )

    date: Mapped[sa.Date] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date de la prévision ou de la vente observée",
    )

    # --- Lien vers la prévision agrégée ---
    sales_forecast_id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("sales_forecasts.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Référence vers la prévision agrégée correspondante",
    )

    # --- Lien vers le produit (MenuItem) ---
    menu_item_id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Produit concerné par la prévision",
    )

    # --- Données de prévision ---
    predicted_sales: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default="0.0",
        comment="Volume de ventes prédit par le modèle",
    )

    actual_sales: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Ventes réelles observées (si disponibles)",
    )

    forecast_horizon: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default="7",
        comment="Horizon de prévision (ex: 7, 15, 30 jours)",
    )

    model_version: Mapped[str | None] = mapped_column(
        sa.String(50),
        nullable=True,
        comment="Version du modèle ML utilisé (ex: xgb_v1)",
    )

    # --- Indicateurs de performance ---
    mae: Mapped[float | None] = mapped_column(
        sa.Float, nullable=True, comment="Mean Absolute Error (MAE)"
    )
    rmse: Mapped[float | None] = mapped_column(
        sa.Float, nullable=True, comment="Root Mean Squared Error (RMSE)"
    )
    mape: Mapped[float | None] = mapped_column(
        sa.Float, nullable=True, comment="Mean Absolute Percentage Error (MAPE)"
    )

    # --- Métadonnées ---
    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création du détail de prévision",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        comment="Horodatage de dernière mise à jour",
    )

    # === Relations ORM ===
    sales_forecast: Mapped["SalesForecast"] = relationship(
        "SalesForecast",
        back_populates="forecast_details",
        lazy="joined",
        doc="Prévision agrégée à laquelle ce détail est rattaché.",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="forecast_details",
        lazy="joined",
        doc="Produit concerné par cette prévision journalière.",
    )

    # === Méthodes utilitaires ===
    def compute_metrics(self) -> None:
        """
        Calcule les indicateurs d’erreur de prévision si les ventes réelles sont disponibles :
        - MAE : Mean Absolute Error
        - RMSE : Root Mean Squared Error
        - MAPE : Mean Absolute Percentage Error
        """
        if self.actual_sales is None or self.predicted_sales is None:
            return

        try:
            error = self.actual_sales - self.predicted_sales
            self.mae = round(abs(error), 3)
            self.rmse = round((error**2) ** 0.5, 3)
            self.mape = (
                round(abs(error / self.actual_sales) * 100, 2)
                if self.actual_sales > 0
                else None
            )
        except Exception:
            self.mae = self.rmse = self.mape = None

    def as_dict(self) -> dict:
        """Retourne une version JSON-friendly pour l’API / dashboard."""
        return {
            "id": self.id,
            "date": self.date.isoformat() if self.date else None,
            "sales_forecast_id": self.sales_forecast_id,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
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

    def __repr__(self) -> str:
        return (
            f"<ForecastDetail(id={self.id}, menu_item_id={self.menu_item_id}, "
            f"date={self.date}, predicted={self.predicted_sales}, "
            f"actual={self.actual_sales}, horizon={self.forecast_horizon}, "
            f"model='{self.model_version}')>"
        )
