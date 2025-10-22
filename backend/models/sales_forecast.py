#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📈 Modèle : SalesForecast (Délice’Go v10.8.2 FULL STABLE ✅)
------------------------------------------------------------
Prévisions agrégées des ventes :
 - par produit (MenuItem)
 - par point de vente (Store)
 - pour une date donnée (date)
Générées par une exécution du pipeline (PipelineRun).

Chaque prévision peut comporter plusieurs détails (ForecastDetail)
pour des analyses fines (jour, heure, météo, etc.).

Compatibilité ascendante :
 - support du champ forecast_horizon (legacy tests)
 - alias predicted_qty ↔ predicted_quantity
 - update_from_details(details) pour agrégation depuis ForecastDetail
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

    # ⚠️ Nullable pour compat tests (ils peuvent créer un objet et l'hydrater ensuite)
    store_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("stores.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=True,
        comment="Magasin ou laboratoire concerné",
    )

    # ⚠️ Nullable pour compat tests
    menu_item_id: Mapped[int | None] = mapped_column(
        mysql.BIGINT(unsigned=True),
        sa.ForeignKey("menu_items.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=True,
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

    # ✅ présent pour compatibilité legacy; défaut 0 attendu par les tests
    forecast_horizon: Mapped[int] = mapped_column(
        sa.SmallInteger,
        nullable=False,
        server_default=text("0"),
        comment="Horizon de prévision en jours (0=J, 1=J+1, etc.)",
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

    store: Mapped["Store | None"] = relationship(
        "Store",
        back_populates="forecasts",
        lazy="selectin",
        doc="Point de vente associé à cette prévision.",
    )

    menu_item: Mapped["MenuItem | None"] = relationship(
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
        return float(self.predicted_quantity or 0.0)

    @predicted_qty.setter
    def predicted_qty(self, value: float):
        self.predicted_quantity = float(value or 0.0)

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

    def update_from_details(self, details: list["ForecastDetail"]) -> None:
        """
        Met à jour la prévision agrégée à partir d'une liste de ForecastDetail.
        Accepte aussi des 'mocks' non-ORM (tests) via getattr() sans toucher à l'ORM.
        """
        if not details:
            return
        total_qty = 0.0
        total_rev = 0.0
        conf_sum = 0.0
        n = 0
        for d in details:
            qty = float(getattr(d, "predicted_qty", getattr(d, "predicted_quantity", 0.0)) or 0.0)
            rev = float(getattr(d, "predicted_revenue", 0.0) or 0.0)
            conf = float(getattr(d, "confidence", 0.0) or 0.0)
            total_qty += qty
            total_rev += rev
            conf_sum += conf
            n += 1
        if n > 0:
            self.predicted_quantity = round(total_qty, 2)
            self.predicted_revenue = round(total_rev, 2)
            self.confidence = round(conf_sum / n, 3)

    def calculate_accuracy(self, actual_qty: float, actual_revenue: float) -> dict:
        """
        Calcule la précision de la prévision par rapport aux ventes réelles.
        
        Args:
            actual_qty: Quantité réelle vendue
            actual_revenue: Chiffre d'affaires réel
            
        Returns:
            dict avec accuracy_qty, accuracy_revenue, variance_qty, variance_revenue
        """
        pred_qty = float(self.predicted_quantity or 0.0)
        pred_rev = float(self.predicted_revenue or 0.0)
        
        # Écarts absolus
        var_qty = actual_qty - pred_qty
        var_rev = actual_revenue - pred_rev
        
        # Précision (100% - % d'erreur absolue)
        acc_qty = 100.0 - (abs(var_qty) / actual_qty * 100) if actual_qty > 0 else 0.0
        acc_rev = 100.0 - (abs(var_rev) / actual_revenue * 100) if actual_revenue > 0 else 0.0
        
        return {
            "accuracy_quantity_pct": round(max(0, acc_qty), 2),
            "accuracy_revenue_pct": round(max(0, acc_rev), 2),
            "variance_quantity": round(var_qty, 2),
            "variance_revenue": round(var_rev, 2),
            "variance_quantity_pct": round((var_qty / pred_qty * 100) if pred_qty > 0 else 0.0, 2),
            "variance_revenue_pct": round((var_rev / pred_rev * 100) if pred_rev > 0 else 0.0, 2),
        }

    def get_confidence_label(self) -> str:
        """
        Retourne un label textuel pour le niveau de confiance.
        
        Returns:
            str: "Très élevée", "Élevée", "Moyenne", "Faible", "Très faible"
        """
        conf = float(self.confidence or 0.0)
        if conf >= 0.9:
            return "Très élevée"
        elif conf >= 0.75:
            return "Élevée"
        elif conf >= 0.5:
            return "Moyenne"
        elif conf >= 0.25:
            return "Faible"
        else:
            return "Très faible"

    def is_reliable(self, min_confidence: float = 0.7) -> bool:
        """
        Indique si la prévision est fiable selon un seuil de confiance.
        
        Args:
            min_confidence: Seuil minimal (défaut: 0.7 = 70%)
            
        Returns:
            bool: True si confiance >= seuil
        """
        return float(self.confidence or 0.0) >= min_confidence

    def days_until_forecast(self) -> int:
        """
        Retourne le nombre de jours entre aujourd'hui et la date de prévision.
        
        Returns:
            int: Nombre de jours (positif = futur, négatif = passé)
        """
        from datetime import date as date_class
        today = date_class.today()
        delta = (self.date - today).days if self.date else 0
        return int(delta)

    def as_dict(self) -> dict:
        """Retourne une représentation JSON pour API / dashboard."""
        return {
            "id": self.id,
            "store_id": self.store_id,
            "store_name": getattr(self.store, "name", None) if self.store else None,
            "menu_item_id": self.menu_item_id,
            "menu_item_name": getattr(self.menu_item, "name", None) if self.menu_item else None,
            "pipeline_run_id": self.pipeline_run_id,
            "date": self.date.isoformat() if self.date else None,
            "predicted_quantity": float(self.predicted_quantity or 0.0),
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
        """Affichage lisible pour logs et debugging."""
        return (
            f"<SalesForecast(id={self.id}, store={self.store_id}, "
            f"item={self.menu_item_id}, date={self.date}, "
            f"qty={self.predicted_quantity}, rev={self.predicted_revenue}, "
            f"conf={self.confidence}, horizon={self.forecast_horizon})>"
        )
