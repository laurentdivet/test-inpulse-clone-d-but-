#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Modèle : ForecastVsActualSummary (Délice’Go v11.3 FINAL)
------------------------------------------------------------
Vue SQL en lecture seule : forecast_vs_actual_summary

Vue d’agrégation des performances prévisions vs ventes réelles :
 - APE moyen
 - biais moyen
 - volumes prévus / réels
 - erreurs cumulées
 - biais total
============================================================
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column

from backend.core.database import Base


class ForecastVsActualSummary(Base):
    """
    Vue SQL : forecast_vs_actual_summary (READ ONLY)
    ------------------------------------------------
    Agrégation par :
      - store_id
      - model_version
    """

    __tablename__ = "forecast_vs_actual_summary"
    __module__ = "backend.models.forecast_vs_actual_summary"

    # Marqueur : c'est une vue SQL, pas une vraie table
    __table_args__ = (
        {"info": {"is_view": True}},
    )

    # ============================================================
    # 🧱 Colonnes principales (PK composite)
    # ============================================================

    store_id: Mapped[int] = mapped_column(
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        comment="Identifiant du magasin",
    )

    model_version: Mapped[str] = mapped_column(
        sa.String(50, collation="utf8mb4_unicode_ci"),
        primary_key=True,
        comment="Version du modèle XGBoost utilisée",
    )

    # ============================================================
    # 📊 Indicateurs agrégés
    # ============================================================

    total_records: Mapped[int | None] = mapped_column(
        sa.Integer,
        nullable=True,
        comment="Nombre total d'enregistrements utilisés",
    )

    avg_ape_percent: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Erreur absolue moyenne (APE %)",
    )

    avg_bias_percent: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Biais moyen (%)",
    )

    total_abs_error: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Erreur absolue cumulée",
    )

    total_forecast: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Quantité totale prédite",
    )

    total_actual: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Quantité totale réellement vendue",
    )

    total_bias_percent: Mapped[float | None] = mapped_column(
        sa.Float,
        nullable=True,
        comment="Biais global (%)",
    )

    last_update: Mapped[sa.DateTime | None] = mapped_column(
        sa.DateTime(timezone=False),
        nullable=True,
        comment="Date de mise à jour de la vue",
    )

    # ============================================================
    # 🧾 Représentation lisible
    # ============================================================

    def __repr__(self) -> str:
        return (
            f"<ForecastVsActualSummary("
            f"store_id={self.store_id}, "
            f"model_version='{self.model_version}', "
            f"avg_ape={self.avg_ape_percent}, "
            f"avg_bias={self.avg_bias_percent}, "
            f"records={self.total_records}"
            f")>"
        )
