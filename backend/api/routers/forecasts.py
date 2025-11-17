#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📈 Router : Forecasts API (v10.8.3)
------------------------------------------------------------
Expose les prévisions de ventes (SalesForecast)
avec jointures sur MenuItem et Store.
============================================================
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.models.sales_forecast import SalesForecast
from backend.models.menu_item import MenuItem
from backend.models.store import Store

router = APIRouter()

# ============================================================
# 🧩 Endpoint principal : /api/forecasts/
# ============================================================

@router.get("/", tags=["forecasts"])
def list_forecasts(
    db: Session = Depends(get_db),
    limit: int = Query(50, ge=1, le=500),
):
    """
    Retourne une liste des prévisions agrégées les plus récentes.
    Limite : 50 (par défaut).
    """
    forecasts = (
        db.query(SalesForecast, MenuItem.name, Store.name.label("store_name"))
        .outerjoin(MenuItem, SalesForecast.menu_item_id == MenuItem.id)
        .outerjoin(Store, SalesForecast.store_id == Store.id)
        .order_by(SalesForecast.date.desc())
        .limit(limit)
        .all()
    )

    results = []
    for f, menu_name, store_name in forecasts:
        results.append({
            "id": f.id,
            "menu_item_id": f.menu_item_id,
            "menu_item_name": menu_name or "Article Non Spécifié",
            "store_id": f.store_id,
            "store_name": store_name or "Magasin Non Spécifié",
            "forecast_date": str(f.date),
            "predicted_quantity": float(f.predicted_quantity or 0),
            "predicted_revenue": float(f.predicted_revenue or 0),
        })

    return results


# ============================================================
# 🧩 Endpoint complémentaire : /api/forecasts/stats
# ============================================================

@router.get("/stats", tags=["forecast_stats"])
def forecasts_summary(db: Session = Depends(get_db)):
    """
    Retourne quelques statistiques globales sur les prévisions :
    - total de prévisions
    - date min / max
    - moyenne des ventes prédites
    """
    result = db.execute("""
        SELECT
            COUNT(*) AS total_forecasts,
            MIN(date) AS first_date,
            MAX(date) AS last_date,
            ROUND(AVG(predicted_quantity), 2) AS avg_quantity,
            ROUND(AVG(predicted_revenue), 2) AS avg_revenue
        FROM sales_forecasts
    """).mappings().first()

    return dict(result or {})
