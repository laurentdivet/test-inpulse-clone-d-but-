#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Route : /analytics (v11.0 Stable ✅)
------------------------------------------------------------
Expose deux vues SQL analytiques :
 - /analytics/forecast-vs-actual  → Comparatif prévisions ↔ ventes
 - /analytics/forecast-summary    → Résumé agrégé (MAPE, biais, CA)
============================================================
"""

from __future__ import annotations
from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

# === Imports internes ===
from backend.db import get_db
from backend.models.forecast_vs_actual_view import ForecastVsActualView
from backend.models.forecast_vs_actual_summary import ForecastVsActualSummary
from backend.api.schemas.analytics import (
    ForecastVsActualOut,
    ForecastVsActualSummaryOut,
)

# ============================================================
# 🔌 Configuration du routeur
# ============================================================
router = APIRouter(prefix="/analytics", tags=["analytics"])

# ============================================================
# 🧮 Route : /analytics/forecast-vs-actual
# ------------------------------------------------------------
# Retourne les lignes de la vue forecast_vs_actual_view
# Filtrage possible : store_id, date_from, date_to, model_version
# ============================================================
@router.get("/forecast-vs-actual", response_model=list[ForecastVsActualOut])
def get_forecast_vs_actual(
    store_id: int | None = Query(None, description="Filtrer par identifiant magasin"),
    date_from: date | None = Query(None, description="Date de début (incluse)"),
    date_to: date | None = Query(None, description="Date de fin (incluse)"),
    model_version: str | None = Query(None, description="Version du modèle XGBoost"),
    db: Session = Depends(get_db),
):
    """Retourne le comparatif prévision ↔ ventes réelles."""
    q = db.query(ForecastVsActualView)

    if store_id is not None:
        q = q.filter(ForecastVsActualView.store_id == store_id)
    if model_version is not None:
        q = q.filter(ForecastVsActualView.model_version == model_version)
    if date_from is not None:
        q = q.filter(ForecastVsActualView.day >= date_from)
    if date_to is not None:
        q = q.filter(ForecastVsActualView.day <= date_to)

    q = q.order_by(ForecastVsActualView.day.desc())
    return q.limit(5000).all()


# ============================================================
# 📈 Route : /analytics/forecast-summary
# ------------------------------------------------------------
# Retourne le résumé agrégé par magasin et version de modèle
# depuis la vue forecast_vs_actual_summary.
# ============================================================
@router.get("/forecast-summary", response_model=list[ForecastVsActualSummaryOut])
def get_forecast_summary(
    store_id: int | None = Query(None, description="Filtrer par identifiant magasin"),
    model_version: str | None = Query(None, description="Version du modèle XGBoost"),
    db: Session = Depends(get_db),
):
    """Retourne le résumé agrégé des performances de prévision."""
    q = db.query(ForecastVsActualSummary)

    if store_id is not None:
        q = q.filter(ForecastVsActualSummary.store_id == store_id)
    if model_version is not None:
        q = q.filter(ForecastVsActualSummary.model_version == model_version)

    q = q.order_by(
        ForecastVsActualSummary.store_id,
        ForecastVsActualSummary.model_version,
    )
    return q.all()
