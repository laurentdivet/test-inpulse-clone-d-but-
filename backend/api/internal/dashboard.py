#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 API Dashboard – Inpulse-AI Clone (Phase 9.16.1 Sync Dash Fix)
------------------------------------------------------------
Harmonisation totale backend ↔ frontend Dash :
 - Corrige l’erreur (1054) sur les fournisseurs (colonne `name`)
 - Ajoute fallback total_sales depuis dashboard_global
 - Uniformise trend → real_revenue / predicted_revenue
============================================================
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.db import get_db

logger = logging.getLogger("api.dashboard")
router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


# ==========================================================
# 1️⃣ Marges brutes par produit
# ==========================================================
@router.get("/margins", summary="Marge brute par produit")
def get_margins(
    q: str | None = Query(None, description="Filtre sur le nom du produit"),
    db: Session = Depends(get_db),
):
    """Retourne la marge brute par produit depuis la vue `dashboard_global`."""
    try:
        sql = """
            SELECT *
            FROM dashboard_global
            {where_clause}
            ORDER BY total_sales DESC;
        """
        if q:
            rows = db.execute(
                text(sql.format(where_clause="WHERE product_name LIKE :q")),
                {"q": f"%{q}%"},
            ).mappings().all()
        else:
            rows = db.execute(text(sql.format(where_clause=""))).mappings().all()
        return {"count": len(rows), "margins": [dict(row) for row in rows]}
    except Exception as e:
        logger.exception(f"Erreur SQL (dashboard_global): {e}")
        raise HTTPException(status_code=500, detail=f"Erreur SQL (dashboard_global): {e}")


# ==========================================================
# 2️⃣ Top 5 fournisseurs
# ==========================================================
@router.get("/suppliers/top5", summary="Top 5 des fournisseurs")
def get_top_suppliers(db: Session = Depends(get_db)):
    """
    Retourne le top 5 des fournisseurs avec leur CA total.
    Agrège à partir de `dashboard_global` en utilisant suppliers.name.
    """
    try:
        sql = """
            SELECT 
                s.name AS supplier_name,
                COALESCE(SUM(g.total_sales), 0) AS total_sales
            FROM suppliers s
            LEFT JOIN dashboard_global g 
                ON g.supplier_name = s.name
            GROUP BY s.id, s.name
            ORDER BY total_sales DESC
            LIMIT 5;
        """
        rows = db.execute(text(sql)).mappings().all()

        if not rows:
            return {"count": 0, "suppliers": []}

        return {"count": len(rows), "suppliers": [dict(row) for row in rows]}
    except Exception as e:
        logger.exception(f"Erreur SQL (suppliers/top5): {e}")
        raise HTTPException(status_code=500, detail=f"Erreur SQL (suppliers/top5): {e}")


# ==========================================================
# 3️⃣ Top 5 produits
# ==========================================================
@router.get("/products/top5", summary="Top 5 des produits")
def get_top_products(db: Session = Depends(get_db)):
    """Retourne le top 5 des produits depuis la vue `dashboard_products_top5`."""
    try:
        rows = db.execute(
            text("SELECT * FROM dashboard_products_top5 ORDER BY total_sales DESC LIMIT 5;")
        ).mappings().all()
        return {"count": len(rows), "products": [dict(row) for row in rows]}
    except Exception as e:
        logger.exception(f"Erreur SQL (dashboard_products_top5): {e}")
        raise HTTPException(status_code=500, detail=f"Erreur SQL (dashboard_products_top5): {e}")


# ==========================================================
# 4️⃣ Vue d’ensemble (KPI globaux)
# ==========================================================
@router.get("/overview", summary="Vue d’ensemble globale du dashboard")
def get_overview(db: Session = Depends(get_db)):
    """Retourne le CA total, la marge et les top produits."""
    try:
        totals = db.execute(text("SELECT * FROM dashboard_totals;")).mappings().first()
        if not totals:
            raise HTTPException(status_code=404, detail="Pas de données disponibles.")

        top_products = db.execute(text("""
            SELECT product_name, SUM(total_sales) AS sales
            FROM dashboard_global
            GROUP BY product_name
            ORDER BY sales DESC
            LIMIT 3;
        """)).mappings().all()

        return {
            "total_sales": float(totals.get("total_sales") or 0.0),
            "total_margin": float(totals.get("total_margin") or 0.0),
            "margin_rate": float(totals.get("margin_rate") or 0.0),
            "top_products": [
                {"product": r["product_name"], "sales": float(r["sales"] or 0.0)}
                for r in top_products
            ],
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Erreur SQL (overview): {e}")
        raise HTTPException(status_code=500, detail=f"Erreur SQL (overview): {e}")


# ==========================================================
# 5️⃣ Évolution CA réel vs prévisionné
# ==========================================================
@router.get("/trend", summary="Évolution CA réel vs prévisionné (30 derniers jours)")
def get_forecast_trend(db: Session = Depends(get_db)):
    """
    Harmonise les champs :
     - real_sales → real_revenue
     - forecast_sales → predicted_revenue
    """
    try:
        rows = db.execute(text("""
            SELECT trend_date,
                   real_sales AS real_revenue,
                   forecast_sales AS predicted_revenue
            FROM dashboard_forecast_trend
            ORDER BY trend_date ASC;
        """)).mappings().all()
        return {"count": len(rows), "trend": [dict(row) for row in rows]}
    except Exception as e:
        logger.exception(f"Erreur SQL (dashboard_forecast_trend): {e}")
        raise HTTPException(status_code=500, detail=f"Erreur SQL (dashboard_forecast_trend): {e}")


# ==========================================================
# 6️⃣ Healthcheck des vues SQL
# ==========================================================
@router.get("/health", summary="Healthcheck des vues SQL du dashboard")
def dashboard_health(db: Session = Depends(get_db)):
    """Vérifie que les vues SQL du dashboard existent et sont accessibles."""
    views = [
        "dashboard_global",
        "dashboard_suppliers_top5",
        "dashboard_products_top5",
        "dashboard_totals",
        "dashboard_forecast_trend",
    ]
    result = {}
    for view in views:
        try:
            db.execute(text(f"SELECT COUNT(*) FROM {view};"))
            result[view] = "✅ OK"
        except Exception as e:
            result[view] = f"❌ Erreur : {e}"
    return {"views_status": result}
