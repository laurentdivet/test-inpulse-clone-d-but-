#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📈 Modèle : SalesForecast (Délice’Go v10.4 Stable ✅)
------------------------------------------------------------
Prévisions agrégées des ventes :
 - par produit (MenuItem)
 - par point de vente (Store)
 - pour une date donnée (date)
Générées par une exécution du pipeline (PipelineRun).

Chaque prévision peut comporter plusieurs détails (ForecastDetail)
pour des analyses fines (jour, heure, météo, etc.).
============================================================
"""

from __future__ import annotations
from datetime import datetime, date as date_type
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db import Base


class SalesForecast(Base):
    """
    Table : sales_forecasts
    -----------------------
    Contient les prévisions agrégées de ventes par produit et magasin.
    """

    __tablename__ = "sales_forecasts"
    __module__ = "backend.models.sales_forecast"

    __table_args__ = (
        sa.UniqueConstraint(
            "store_id", "menu_item_id", "date",
            name="uq_salesforecast_unique_key"
        ),
        sa.Index("ix_salesforecast_store_id", "store_id"),
        sa.Index("ix_salesforecast_menu_item_id", "menu_item_id"),
        sa.Index("ix_salesforecast_date", "date"),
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
        comment="Identifiant unique de la prévision",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Magasin ou laboratoire concerné",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="Produit (MenuItem) concerné",
    )

    pipeline_run_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("pipeline_runs.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True,
        comment="Run du pipeline ayant généré cette prévision",
    )

    date: Mapped[date_type] = mapped_column(
        sa.Date,
        nullable=False,
        index=True,
        comment="Date cible de la prévision",
    )

    predicted_quantity: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0"),
        comment="Quantité totale prévisionnelle pour ce produit/date",
    )

    predicted_revenue: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0"),
        comment="Chiffre d’affaires prévisionnel (€ TTC)",
    )

    confidence: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        server_default=text("0"),
        comment="Niveau de confiance de la prévision (0.0 → 1.0)",
    )

    # ============================================================
    # 🕓 Métadonnées
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=func.current_timestamp(),
        comment="Date de création de la prévision",
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="Dernière mise à jour de la prévision",
    )

    # ============================================================
    # 🔗 Relations ORM
    # ============================================================

    store: Mapped["Store"] = relationship(
        "Store",
        back_populates="forecasts",
        lazy="selectin",
        doc="Point de vente associé à cette prévision.",
    )

    menu_item: Mapped["MenuItem"] = relationship(
        "MenuItem",
        back_populates="forecasts",
        lazy="selectin",
        doc="Produit concerné par cette prévision.",
    )

    pipeline_run: Mapped["PipelineRun | None"] = relationship(
        "PipelineRun",
        back_populates="forecasts",
        lazy="selectin",
        doc="Exécution du pipeline ayant généré cette prévision.",
    )

    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="forecast",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Détails journaliers ou horaires liés à cette prévision.",
    )

    # ============================================================
    # ⚙️ Méthodes utilitaires
    # ============================================================

    @property
    def predicted_qty(self) -> float:
        """Alias rétrocompatible pour predicted_quantity."""
        return self.predicted_quantity

    @predicted_qty.setter
    def predicted_qty(self, value: float):
        self.predicted_quantity = value

    def compute_revenue(self, unit_price: float | None = None) -> float:
        """Calcule le CA prévisionnel à partir du prix unitaire."""
        try:
            if unit_price is None and getattr(self.menu_item, "selling_price", None):
                unit_price = float(self.menu_item.selling_price or 0.0)
            self.predicted_revenue = round(
                float(self.predicted_quantity or 0.0) * float(unit_price or 0.0), 2
            )
        except Exception:
            self.predicted_revenue = 0.0
        return self.predicted_revenue

    def as_dict(self) -> dict:
        """Retourne une représentation JSON pour API / dashboard."""
        return {
            "id": self.id,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "pipeline_run_id": self.pipeline_run_id,
            "date": self.date.isoformat() if self.date else None,
            "predicted_quantity": float(self.predicted_quantity or 0.0),
            "predicted_revenue": float(self.predicted_revenue or 0.0),
            "confidence": float(self.confidence or 0.0),
            "created_at": (
                self.created_at.isoformat() if self.created_at else None
            ),
            "updated_at": (
                self.updated_at.isoformat() if self.updated_at else None
            ),
        }

    def __repr__(self) -> str:
        """Affichage lisible pour logs et debugging."""
        return (
            f"<SalesForecast(id={self.id}, store={self.store_id}, "
            f"item={self.menu_item_id}, date={self.date}, "
            f"qty={self.predicted_quantity}, rev={self.predicted_revenue})>"
        )
