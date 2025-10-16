#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 API Internal Dashboard – Inpulse-AI Clone (v10.4.2 Stable ✅)
------------------------------------------------------------
Routes internes pour le back-office :
 - Synthèse prévisionnelle (dashboard_global)
 - Top 5 produits et fournisseurs
 - Évolution du CA prévisionnel
 - Healthcheck des vues SQL
============================================================
"""

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.db import get_db

# ============================================================
# 🔗 Routeur principal
# ============================================================
logger = logging.getLogger("api.internal.dashboard")

router = APIRouter(
    prefix="/api/internal/dashboard",
    tags=["Internal Dashboard"],
    responses={404: {"description": "Ressource non trouvée"}},
)

# ============================================================
# 🧩 Helpers génériques
# ============================================================
def _query_all(db: Session, sql: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """Exécute une requête SQL et retourne la liste des lignes sous forme de dicts."""
    try:
        res = db.execute(text(sql), params or {}).mappings().all()
        return [dict(r) for r in res]
    except Exception as e:
        logger.exception("Erreur SQL")
        raise HTTPException(status_code=500, detail=f"Erreur SQL: {e}")


def _query_first(db: Session, sql: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    """Retourne la première ligne d’une requête SQL (ou None)."""
    rows = _query_all(db, sql, params)
    return rows[0] if rows else None


# ============================================================
# 1️⃣ Synthèse quotidienne (proxy sur dashboard_global)
# ============================================================
@router.get("/margins", summary="Synthèse quotidienne (dashboard_global)")
def get_margins(
    q: Optional[str] = Query(
        None,
        description="Filtre texte appliqué sur la date (LIKE '2025-10')",
    ),
    db: Session = Depends(get_db),
):
    """
    Retourne les totaux par jour depuis `dashboard_global` :
    - forecast_date
    - total_predicted_revenue
    - total_predicted_qty
    - avg_temperature
    - stores_count / products_count
    """
    where = "WHERE CAST(forecast_date AS CHAR) LIKE :q" if q else ""
    params = {"q": f"%{q}%"} if q else {}
    sql = f"""
        SELECT *
        FROM dashboard_global
        {where}
        ORDER BY forecast_date DESC;
    """
    rows = _query_all(db, sql, params)
    return {"count": len(rows), "rows": rows}


# ============================================================
# 2️⃣ Top 5 fournisseurs
# ============================================================
@router.get("/suppliers/top5", summary="Top 5 des fournisseurs (prévisionnel)")
def get_top_suppliers(db: Session = Depends(get_db)):
    """
    Vue : dashboard_suppliers_top5
    Champs :
      - supplier_id, supplier_name
      - total_predicted_revenue
    """
    sql = """
        SELECT supplier_id, supplier_name, total_predicted_revenue
        FROM dashboard_suppliers_top5
        ORDER BY total_predicted_revenue DESC
        LIMIT 5;
    """
    rows = _query_all(db, sql)
    return {"count": len(rows), "suppliers": rows}


# ============================================================
# 3️⃣ Top 5 produits
# ============================================================
@router.get("/products/top5", summary="Top 5 des produits (prévisionnel)")
def get_top_products(db: Session = Depends(get_db)):
    """
    Vue : dashboard_products_top5
    Champs :
      - menu_item_id, menu_item_name
      - total_predicted_revenue, total_predicted_qty
    """
    sql = """
        SELECT menu_item_id, menu_item_name,
               total_predicted_revenue, total_predicted_qty
        FROM dashboard_products_top5
        ORDER BY total_predicted_revenue DESC
        LIMIT 5;
    """
    rows = _query_all(db, sql)
    return {"count": len(rows), "products": rows}


# ============================================================
# 4️⃣ Vue d’ensemble (KPI globaux)
# ============================================================
@router.get("/overview", summary="Vue d’ensemble globale (prévisionnel)")
def get_overview(db: Session = Depends(get_db)):
    """
    Retourne les KPI journaliers pour la dernière date disponible :
      - total_predicted_revenue / qty / avg_temperature
      - stores_count / products_count
      - top 3 produits par CA
    """
    latest = _query_first(db, "SELECT MAX(forecast_date) AS forecast_date FROM dashboard_global;")
    latest_date = latest.get("forecast_date") if latest else None

    if not latest_date:
        logger.warning("⚠️ Aucune donnée trouvée dans dashboard_global.")
        return {
            "forecast_date": None,
            "total_predicted_revenue": 0.0,
            "total_predicted_qty": 0.0,
            "avg_temperature": 0.0,
            "stores_count": 0,
            "products_count": 0,
            "top_products": [],
        }

    totals = _query_first(
        db,
        """
        SELECT *
        FROM dashboard_global
        WHERE forecast_date = :d
        """,
        {"d": latest_date},
    )

    if not totals:
        logger.warning(f"⚠️ Aucune ligne trouvée pour la date {latest_date}.")
        return {
            "forecast_date": latest_date,
            "total_predicted_revenue": 0.0,
            "total_predicted_qty": 0.0,
            "avg_temperature": 0.0,
            "stores_count": 0,
            "products_count": 0,
            "top_products": [],
        }

    top_products = _query_all(
        db,
        """
        SELECT menu_item_name AS product, total_predicted_revenue AS sales
        FROM dashboard_products_top5
        ORDER BY sales DESC
        LIMIT 3;
        """,
    )

    return {
        "forecast_date": str(totals["forecast_date"]),
        "total_predicted_revenue": float(totals.get("total_predicted_revenue") or 0.0),
        "total_predicted_qty": float(totals.get("total_predicted_qty") or 0.0),
        "avg_temperature": float(totals.get("avg_temperature") or 0.0),
        "stores_count": int(totals.get("stores_count") or 0),
        "products_count": int(totals.get("products_count") or 0),
        "top_products": [
            {"product": r["product"], "sales": float(r.get("sales") or 0.0)}
            for r in top_products
        ],
    }


# ============================================================
# 5️⃣ Évolution prévisionnelle (dashboard_forecast_trend)
# ============================================================
@router.get("/trend", summary="Évolution prévisionnelle (CA & quantités)")
def get_forecast_trend(db: Session = Depends(get_db)):
    """
    Vue : dashboard_forecast_trend
    Champs :
      - forecast_date, store_name, menu_item_name
      - predicted_qty, predicted_revenue, avg_temperature,
        weather_condition, avg_confidence
    """
    sql = """
        SELECT forecast_date,
               store_name,
               menu_item_name,
               predicted_qty,
               predicted_revenue,
               avg_temperature,
               weather_condition,
               avg_confidence
        FROM dashboard_forecast_trend
        ORDER BY forecast_date ASC, store_name ASC, menu_item_name ASC;
    """
    rows = _query_all(db, sql)
    return {"count": len(rows), "trend": rows}


# ============================================================
# 6️⃣ Healthcheck des vues SQL
# ============================================================
@router.get("/health", summary="Healthcheck des vues SQL du dashboard")
def dashboard_health(db: Session = Depends(get_db)):
    """Vérifie l’existence et l’accessibilité des vues SQL du dashboard."""
    views = [
        "dashboard_global",
        "dashboard_suppliers_top5",
        "dashboard_products_top5",
        "dashboard_totals",
        "dashboard_forecast_trend",
    ]
    result: Dict[str, str] = {}
    for view in views:
        try:
            db.execute(text(f"SELECT COUNT(*) FROM {view};"))
            result[view] = "✅ OK"
        except Exception as e:
            result[view] = f"❌ Erreur : {e}"
    return {"views_status": result}
