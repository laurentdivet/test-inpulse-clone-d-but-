#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧮 Modèle : ForecastVsActualView (Délice’Go v11.3 FINAL)
------------------------------------------------------------
Vue SQL en lecture seule : forecast_vs_actual_view

Compare les prévisions XGBoost aux ventes réelles :
 - par jour
 - par magasin
 - par produit

Colonnes : jour, store_id, menu_item_id, model_version,
forecast_qty, actual_qty, abs_error, ape_percent, last_update.
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column

from backend.core.database import Base


class ForecastVsActualView(Base):
    """
    Vue SQL : forecast_vs_actual_view (READ ONLY)
    ---------------------------------------------
    Consommée par :
     - dashboard Forecast vs Réel
     - monitoring pipeline
     - export de performance
    """

    __tablename__ = "forecast_vs_actual_view"
    __module__ = "backend.models.forecast_vs_actual_view"

    # Marqueur de vue SQL (pour migrations / validate_schema)
    __table_args__ = (
        {"info": {"is_view": True}},
    )

    # ============================================================
    # 🧱 Clé primaire composite (jour + magasin + produit)
    # ============================================================

    day: Mapped[sa.Date] = mapped_column(
        sa.Date,
        primary_key=True,
        comment="Date de la prévision",
    )

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        comment="Identifiant du magasin",
    )

    menu_item_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        comment="Identifiant du produit (MenuItem)",
    )

    # ============================================================
    # 📊 Colonnes de performance prévisionnelle
    # ============================================================

    model_version: Mapped[str | None] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        nullable=True,
        comment="Version du modèle utilisée pour cette prévision",
    )

    forecast_qty: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Quantité prédite",
    )

    actual_qty: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Quantité réellement vendue",
    )

    abs_error: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Erreur absolue (|prévu - réel|)",
    )

    ape_percent: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Erreur relative en % : abs_error / actual_qty",
    )

    last_update: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=True,
        comment="Horodatage de mise à jour de la vue",
    )

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<ForecastVsActualView("
            f"day={self.day}, store_id={self.store_id}, "
            f"menu_item_id={self.menu_item_id}, "
            f"forecast_qty={self.forecast_qty}, actual_qty={self.actual_qty}"
            f")>"
        )
