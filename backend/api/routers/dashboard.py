#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Router : Dashboard API (v10.8.3)
------------------------------------------------------------
Expose les vues SQL de synthèse utilisées par les dashboards :
 - dashboard_global
 - dashboard_products_top5
 - dashboard_suppliers_top5
 - dashboard_totals
 - dashboard_forecast_trend
============================================================
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.db import get_db

router = APIRouter()


# ============================================================
# 🧩 /api/dashboard/overview
# ============================================================
@router.get("/overview", tags=["dashboard"])
def dashboard_overview(db: Session = Depends(get_db)):
    """Retourne les données de synthèse globales."""
    try:
        rows = db.execute(text("SELECT * FROM dashboard_totals")).mappings().all()
        if not rows:
            return {"total_sales": 0, "total_margin": 0, "margin_rate": 0, "top_products": []}
        
        first_row = rows[0]
        return {
            "total_sales": float(first_row.get("total_real_revenue", 0)),
            "total_margin": float(first_row.get("total_margin", 0)), 
            "margin_rate": float(first_row.get("margin_rate", 0)),
            "top_products": []
        }
    except Exception:
        return {"total_sales": 0, "total_margin": 0, "margin_rate": 0, "top_products": []}


# ============================================================
# 🧩 /api/dashboard/products/top5
# ============================================================
@router.get("/products/top5", tags=["dashboard"])
def dashboard_products_top5(db: Session = Depends(get_db)):
    """Top 5 des produits les plus vendus (prévisions agrégées)."""
    rows = db.execute(text("SELECT * FROM dashboard_products_top5")).mappings().all()
    return {
        "count": len(rows),
        "products": [dict(row) for row in rows]
    }


# ============================================================
# 🧩 /api/dashboard/suppliers/top5
# ============================================================
@router.get("/suppliers/top5", tags=["dashboard"])
def dashboard_suppliers_top5(db: Session = Depends(get_db)):
    """Top 5 des fournisseurs principaux."""
    rows = db.execute(text("SELECT * FROM dashboard_suppliers_top5")).mappings().all()
    return {
        "count": len(rows),
        "suppliers": [dict(row) for row in rows]
    }


# ============================================================
# 🧩 /api/dashboard/margins
# ============================================================
@router.get("/margins", tags=["dashboard"])
def dashboard_margins(db: Session = Depends(get_db)):
    """Données de marges par produit."""
    try:
        rows = db.execute(text("""
            SELECT 
                mi.name as product_name,
                SUM(sf.predicted_revenue) as predicted_revenue,
                0 as real_revenue,
                0 as margin
            FROM sales_forecasts sf
            JOIN menu_items mi ON sf.menu_item_id = mi.id
            GROUP BY mi.id, mi.name
            LIMIT 10
        """)).mappings().all()
        return {
            "count": len(rows),
            "margins": [dict(row) for row in rows]
        }
    except Exception:
        return {"count": 0, "margins": []}


# ============================================================
# 🧩 /api/dashboard/trend
# ============================================================
@router.get("/trend", tags=["dashboard"])
def dashboard_trend(db: Session = Depends(get_db)):
    """Tendances des ventes prédites vs réelles."""
    try:
        rows = db.execute(text("SELECT * FROM dashboard_forecast_trend LIMIT 30")).mappings().all()
        return {
            "count": len(rows),
            "trend": [dict(row) for row in rows]
        }
    except Exception:
        return {"count": 0, "trend": []}


# ============================================================
# 🧩 /api/dashboard/health
# ============================================================
@router.get("/health", tags=["dashboard"])
def dashboard_health(db: Session = Depends(get_db)):
    """État de santé des vues dashboard."""
    views_status = {}
    views = ["dashboard_global", "dashboard_products_top5", "dashboard_suppliers_top5", 
             "dashboard_totals", "dashboard_forecast_trend"]
    
    for view_name in views:
        try:
            result = db.execute(text(f"SELECT COUNT(*) as count FROM {view_name}")).scalar()
            views_status[view_name] = {"exists": True, "count": result}
        except Exception as e:
            views_status[view_name] = {"exists": False, "error": str(e)}
    
    return {"views_status": views_status}


# ============================================================
# 🧩 Legacy endpoints (rétrocompatibilité)
# ============================================================
@router.get("/global", tags=["dashboard"])
def dashboard_global(db: Session = Depends(get_db)):
    """Retourne les données globales du dashboard principal."""
    rows = db.execute(text("SELECT * FROM dashboard_global")).mappings().all()
    return list(rows)


@router.get("/products_top5", tags=["dashboard"])
def dashboard_products_top5_legacy(db: Session = Depends(get_db)):
    """Legacy: Top 5 des produits."""
    rows = db.execute(text("SELECT * FROM dashboard_products_top5")).mappings().all()
    return list(rows)


@router.get("/suppliers_top5", tags=["dashboard"])
def dashboard_suppliers_top5_legacy(db: Session = Depends(get_db)):
    """Legacy: Top 5 des fournisseurs."""
    rows = db.execute(text("SELECT * FROM dashboard_suppliers_top5")).mappings().all()
    return list(rows)


@router.get("/totals", tags=["dashboard"])
def dashboard_totals(db: Session = Depends(get_db)):
    """Total global des ventes, prévisions et écarts."""
    rows = db.execute(text("SELECT * FROM dashboard_totals")).mappings().all()
    return list(rows)
