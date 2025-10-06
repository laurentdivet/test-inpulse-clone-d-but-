"""
Modèle : SalesForecast
----------------------------------------
Représente les prévisions agrégées des ventes par produit (MenuItem),
générées automatiquement par le pipeline de Machine Learning (XGBoost).
Chaque enregistrement correspond à une prévision sur une date donnée
et peut être détaillé dans la table ForecastDetail.
"""

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db import Base


class SalesForecast(Base):
    __tablename__ = "sales_forecasts"

    # === Colonnes principales ===
    id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
        comment="Identifiant unique de la prévision agrégée",
    )

    # --- Lien vers le produit (MenuItem) ---
    menu_item_id: Mapped[int] = mapped_column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
        comment="Référence du produit concerné par la prévision",
    )

    # --- Données de prévision ---
    date: Mapped[sa.Date] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date prévue (jour de vente future)",
    )

    predicted_sales: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0.0"),
        comment="Volume de ventes prédit pour cette date",
    )

    confidence_interval: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Intervalle de confiance de la prévision (±)",
    )

    forecast_horizon: Mapped[int] = mapped_column(
        sa.Integer,
        nullable=False,
        server_default=text("7"),
        comment="Horizon de prévision en jours (7, 15, 30, etc.)",
    )

    model_version: Mapped[str | None] = mapped_column(
        sa.String(50),
        nullable=True,
        server_default=text("'xgb_v1'"),
        comment="Version du modèle de Machine Learning utilisé",
    )

    # --- Métadonnées ---
    created_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Horodatage de création de la prévision",
    )

    updated_at: Mapped[sa.DateTime] = mapped_column(
        sa.DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Date de dernière mise à jour",
    )

    # === Relations ORM ===
    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="sales_forecasts",
        lazy="joined",
        doc="Produit (MenuItem) auquel cette prévision est associée.",
    )

    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="sales_forecast",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Détails des prévisions (ventes journalières, météo, etc.).",
    )

    # === Méthodes utilitaires ===
    def as_dict(self) -> dict:
        """Retourne une représentation dictionnaire, utile pour l'API ou le dashboard."""
        return {
            "id": self.id,
            "menu_item_id": self.menu_item_id,
            "date": self.date.isoformat() if self.date else None,
            "predicted_sales": self.predicted_sales,
            "confidence_interval": self.confidence_interval,
            "forecast_horizon": self.forecast_horizon,
            "model_version": self.model_version,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    # === Représentation lisible ===
    def __repr__(self) -> str:
        return (
            f"<SalesForecast(id={self.id}, menu_item_id={self.menu_item_id}, "
            f"date={self.date}, predicted_sales={self.predicted_sales}, "
            f"horizon={self.forecast_horizon}, model='{self.model_version}')>"
        )
