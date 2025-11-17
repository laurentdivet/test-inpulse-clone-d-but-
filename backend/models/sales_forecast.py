#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📈 Modèle : SalesForecast (Délice’Go v14.2 FULL STABLE)
------------------------------------------------------------
Prévision agrégée des ventes :
 - par produit (MenuItem)
 - par point de vente (Store)
 - par date (jour)
 - via un run du pipeline (PipelineRun)

Points clés :
 - Compatibilité totale SQLAlchemy 2.0
 - forecast_horizon supporté (legacy Inpulse)
 - alias predicted_qty ↔ predicted_quantity
 - compute_revenue() robuste
 - update_from_details() compatible mocks/tests
============================================================
"""

from __future__ import annotations

from datetime import datetime, date as date_type
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func, text

# Base ORM unique du projet
from backend.core.database import Base


class SalesForecast(Base):
    """
    Table : sales_forecasts
    -----------------------
    Prévisions agrégées par produit, magasin et date.
    """

    __tablename__ = "sales_forecasts"
    __module__ = "backend.models.sales_forecast"

    __table_args__ = (
        sa.UniqueConstraint(
            "store_id", "menu_item_id", "date",
            name="uq_salesforecast_store_item_date"
        ),
        sa.Index("ix_salesforecast_store", "store_id"),
        sa.Index("ix_salesforecast_item", "menu_item_id"),
        sa.Index("ix_salesforecast_date", "date"),
        sa.Index("ix_salesforecast_pipeline_run", "pipeline_run_id"),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    # ============================================================
    # Colonnes principales
    # ============================================================

    id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="ID unique de la prévision",
    )

    # ⚠️ Nullable pour tests legacy / mocks
    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=True,
        comment="Magasin concerné",
    )

    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=True,
        comment="Produit concerné",
    )

    pipeline_run_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("pipeline_runs.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        comment="Run pipeline ayant généré la prévision",
    )

    date: Mapped[date_type] = mapped_column(
        sa.Date,
        nullable=False,
        comment="Date cible de la prévision",
    )

    predicted_quantity: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0"),
        comment="Quantité prévisionnelle agrégée",
    )

    predicted_revenue: Mapped[float] = mapped_column(
        sa.Float,
        nullable=False,
        server_default=text("0"),
        comment="Chiffre d’affaires prévisionnel",
    )

    confidence: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        server_default=text("0"),
        comment="Confiance de la prévision (0.0 → 1.0)",
    )

    # Support legacy
    forecast_horizon: Mapped[int] = mapped_column(
        sa.SmallInteger,
        nullable=False,
        server_default=text("0"),
        comment="Horizon de prévision (jours)",
    )

    # ============================================================
    # Horodatage
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    )

    # ============================================================
    # Relations ORM
    # ============================================================

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="forecasts",
        lazy="selectin",
    )

    menu_item: Mapped["MenuItem | None"] = relationship(
        "MenuItem",
        back_populates="forecasts",
        lazy="selectin",
    )

    pipeline_run: Mapped["PipelineRun | None"] = relationship(
        "PipelineRun",
        back_populates="forecasts",
        lazy="selectin",
    )

    forecast_details: Mapped[list["ForecastDetail"]] = relationship(
        "ForecastDetail",
        back_populates="forecast",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # ============================================================
    # Méthodes utilitaires
    # ============================================================

    # Alias rétrocompatible
    @property
    def predicted_qty(self) -> float:
        return float(self.predicted_quantity or 0.0)

    @predicted_qty.setter
    def predicted_qty(self, value: float):
        self.predicted_quantity = float(value or 0.0)

    def compute_revenue(self, unit_price: float | None = None) -> float:
        """
        Calcule le chiffre d’affaires prévisionnel.
        Si unit_price est None, utilise le prix du MenuItem.
        """
        try:
            if unit_price is None:
                unit_price = float(getattr(self.menu_item, "selling_price", 0.0) or 0.0)

            self.predicted_revenue = round(
                float(self.predicted_quantity or 0.0) * float(unit_price), 2
            )
        except Exception:
            self.predicted_revenue = 0.0

        return self.predicted_revenue

    def update_from_details(self, details: list["ForecastDetail"] = None) -> None:
        """
        Agrège les détails ForecastDetail pour produire la prévision finale.
        Compatible ORM + mocks de tests.
        """
        # Si aucun details fourni, utiliser self.forecast_details
        if details is None:
            details = getattr(self, "forecast_details", [])
        
        if not details:
            return

        qty_total = 0.0
        rev_total = 0.0
        conf_sum = 0.0
        n = 0

        for d in details:
            # Some test mocks or DB rows may contain None for these fields.
            # Use `or 0.0` to coerce None -> 0.0 before casting to float.
            qty = float(getattr(d, "predicted_quantity", getattr(d, "predicted_qty", 0.0)) or 0.0)
            rev = float(getattr(d, "predicted_revenue", 0.0) or 0.0)
            conf = float(getattr(d, "confidence", 0.0) or 0.0)
            qty_total += qty
            rev_total += rev
            conf_sum += conf
            n += 1

        self.predicted_quantity = round(qty_total, 2)
        self.predicted_revenue = round(rev_total, 2)
        self.confidence = round(conf_sum / n, 3) if n > 0 else 0.0
        self.forecast_horizon = n  # Nombre de jours de prévision

    def calculate_accuracy(self, actual_qty: float, actual_rev: float) -> dict:
        """
        Calcule la précision de la prévision par rapport aux ventes réelles.
        """
        pred_qty = float(self.predicted_quantity or 0.0)
        pred_rev = float(self.predicted_revenue or 0.0)

        var_qty = actual_qty - pred_qty
        var_rev = actual_rev - pred_rev

        acc_qty = 100 - (abs(var_qty) / actual_qty * 100) if actual_qty > 0 else 0
        acc_rev = 100 - (abs(var_rev) / actual_rev * 100) if actual_rev > 0 else 0

        return {
            "accuracy_qty_pct": round(max(0, acc_qty), 2),
            "accuracy_rev_pct": round(max(0, acc_rev), 2),
            "variance_qty": round(var_qty, 2),
            "variance_rev": round(var_rev, 2),
            "variance_qty_pct": round((var_qty / pred_qty * 100) if pred_qty > 0 else 0, 2),
            "variance_rev_pct": round((var_rev / pred_rev * 100) if pred_rev > 0 else 0, 2),
        }

    def get_confidence_label(self) -> str:
        """
        Retourne un label textuel selon la confiance.
        """
        c = float(self.confidence or 0.0)
        if c >= 0.9:
            return "Très élevée"
        if c >= 0.75:
            return "Élevée"
        if c >= 0.5:
            return "Moyenne"
        if c >= 0.25:
            return "Faible"
        return "Très faible"

    def days_until_forecast(self) -> int:
        """Jours restants avant cette prévision."""
        from datetime import date
        return (self.date - date.today()).days if self.date else 0

    def is_reliable(self, min_conf: float = 0.7) -> bool:
        """True si la confiance est suffisante."""
        return float(self.confidence or 0.0) >= min_conf

    def as_dict(self) -> dict:
        """Représentation JSON-ready."""
        return {
            "id": self.id,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None),
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None),
            "pipeline_run_id": self.pipeline_run_id,
            "date": self.date.isoformat() if self.date else None,
            "predicted_quantity": self.predicted_qty,
            "predicted_qty": self.predicted_qty,  # Alias pour compatibilité tests
            "predicted_revenue": float(self.predicted_revenue or 0.0),
            "confidence": float(self.confidence or 0.0),
            "confidence_label": self.get_confidence_label(),
            "forecast_horizon": int(self.forecast_horizon or 0),
            "days_until_forecast": self.days_until_forecast(),
            "is_reliable": self.is_reliable(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return (
            f"<SalesForecast id={self.id} store={self.store_id} "
            f"item={self.menu_item_id} date={self.date} "
            f"qty={self.predicted_quantity} rev={self.predicted_revenue} "
            f"conf={self.confidence}>"
        )
