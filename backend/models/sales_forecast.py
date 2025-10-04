"""
Modèle : SalesForecast
Prévisions agrégées des ventes par produit, générées par le pipeline ML.
Chaque prévision peut être détaillée dans ForecastDetail.
"""

import sqlalchemy as sa
from sqlalchemy import orm
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class SalesForecast(Base):
    __tablename__ = "sales_forecasts"

    # === Colonnes principales ===
    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True,
    )

    # --- Lien vers le produit (MenuItem) ---
    menu_item_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )

    # --- Données de prévision ---
    date = sa.Column(sa.Date, nullable=False, index=True)
    predicted_sales = sa.Column(sa.Float, nullable=False, server_default="0.0")
    confidence_interval = sa.Column(sa.Float, nullable=True)
    forecast_horizon = sa.Column(sa.Integer, nullable=False, server_default="7")  # 7, 15, 30 jours
    model_version = sa.Column(sa.String(50), nullable=True)

    # --- Métadonnées ---
    created_at = sa.Column(
        sa.DateTime,
        server_default=func.current_timestamp(),
        nullable=False,
    )

    # === Relations ORM ===

    # Produit lié
    menu_item = orm.relationship("MenuItem", back_populates="sales_forecasts")

    # Détails liés (via sales_forecast_id)
    forecast_details = orm.relationship(
        "ForecastDetail",
        back_populates="sales_forecast",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # === Méthodes utilitaires ===
    def __repr__(self):
        return (
            f"<SalesForecast(menu_item_id={self.menu_item_id}, date={self.date}, "
            f"predicted_sales={self.predicted_sales}, horizon={self.forecast_horizon}, "
            f"model_version='{self.model_version}')>"
        )
