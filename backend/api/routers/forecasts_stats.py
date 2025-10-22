#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Router : Forecasts Stats API (v10.8.3)
------------------------------------------------------------
Expose des statistiques globales sur les prévisions de ventes :
- volume total
- dates min/max
- moyenne des ventes prédites
- top produits / magasins
============================================================
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.db import get_db

router = APIRouter()

# ============================================================
# 🧩 Endpoint principal : /api/forecasts/stats
# ============================================================

@router.get("/", tags=["forecast_stats"])
def get_forecasts_stats(db: Session = Depends(get_db)):
    """
    Retourne des statistiques agrégées sur la table sales_forecasts.
    """
    result = db.execute(text("""
        SELECT
            COUNT(*) AS total_forecasts,
            MIN(forecast_date) AS first_date,
            MAX(forecast_date) AS last_date,
            ROUND(AVG(predicted_sales), 2) AS avg_sales
        FROM sales_forecasts
    """)).mappings().first()

    return dict(result or {})


# ============================================================
# 🧩 Endpoint complémentaire : /api/forecasts/stats/top-products
# ============================================================

@router.get("/top-products", tags=["forecast_stats"])
def top_products(db: Session = Depends(get_db), limit: int = 5):
    """
    Retourne les produits les plus prévus (par volume de ventes prédites).
    """
    query = text(f"""
        SELECT
            m.name AS product_name,
            ROUND(SUM(f.predicted_sales), 2) AS total_predicted_sales
        FROM sales_forecasts f
        JOIN menu_items m ON f.menu_item_id = m.id
        GROUP BY m.id
        ORDER BY total_predicted_sales DESC
        LIMIT {limit}
    """)
    rows = db.execute(query).mappings().all()
    return list(rows)


# ============================================================
# 🧩 Endpoint complémentaire : /api/forecasts/stats/top-stores
# ============================================================

@router.get("/top-stores", tags=["forecast_stats"])
def top_stores(db: Session = Depends(get_db), limit: int = 5):
    """
    Retourne les magasins les plus actifs en volume de ventes prédites.
    """
    query = text(f"""
        SELECT
            s.name AS store_name,
            ROUND(SUM(f.predicted_sales), 2) AS total_predicted_sales
        FROM sales_forecasts f
        JOIN stores s ON f.store_id = s.id
        GROUP BY s.id
        ORDER BY total_predicted_sales DESC
        LIMIT {limit}
    """)
    rows = db.execute(query).mappings().all()
    return list(rows)
