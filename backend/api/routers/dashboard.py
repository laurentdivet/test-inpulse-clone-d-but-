#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
API Dashboard - Inpulse-AI Clone (Phase 7 Stable)
------------------------------------------------------------
Expose les vues SQL du dashboard :
 - dashboard_global
 - dashboard_suppliers_top5
 - dashboard_products_top5
 - dashboard_totals
 - dashboard_forecast_trend
============================================================
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.db import get_db  # ✅ Import absolu cohérent

# ⚠️ On retire le prefix "/dashboard" ici
# (le prefix global "/api/dashboard" est ajouté dans main.py)
router = APIRouter(tags=["Dashboard"])

# ==========================================================
# 1️⃣ Marges brutes par produit
# ==========================================================
@router.get("/margins", summary="Marge brute par produit")
def get_margins(
    q: str | None = Query(None, description="Filtre sur le nom du produit"),
    db: Session = Depends(get_db),
):
    """
    Retourne la marge brute par produit depuis la vue `dashboard_global`.
    Si `q` est fourni, filtre sur le nom du produit.
    """
    try:
        if q:
            query = text("""
                SELECT *
                FROM dashboard_global
                WHERE product_name LIKE :q
                ORDER BY total_sales DESC;
            """)
            rows = db.execute(query, {"q": f"%{q}%"}).mappings().all()
        else:
            rows = db.execute(
                text("SELECT * FROM dashboard_global ORDER BY total_sales DESC;")
            ).mappings().all()

        return {"count": len(rows), "margins": [dict(row) for row in rows]}

    except Exception as e:
        raise HTTPException(
            500, f"Erreur SQL (dashboard_global) : {e}"
        )


# ==========================================================
# 2️⃣ Top 5 fournisseurs
# ==========================================================
@router.get("/suppliers/top5", summary="Top 5 des fournisseurs")
def get_top_suppliers(db: Session = Depends(get_db)):
    """Retourne le top 5 des fournisseurs depuis la vue `dashboard_suppliers_top5`."""
    try:
        rows = db.execute(text("SELECT * FROM dashboard_suppliers_top5;")).mappings().all()
        return {"count": len(rows), "suppliers": [dict(row) for row in rows]}
    except Exception as e:
        raise HTTPException(500, f"Erreur SQL (dashboard_suppliers_top5) : {e}")


# ==========================================================
# 3️⃣ Top 5 produits
# ==========================================================
@router.get("/products/top5", summary="Top 5 des produits")
def get_top_products(db: Session = Depends(get_db)):
    """Retourne le top 5 des produits depuis la vue `dashboard_products_top5`."""
    try:
        rows = db.execute(text("SELECT * FROM dashboard_products_top5;")).mappings().all()
        return {"count": len(rows), "products": [dict(row) for row in rows]}
    except Exception as e:
        raise HTTPException(500, f"Erreur SQL (dashboard_products_top5) : {e}")


# ==========================================================
# 4️⃣ Vue d’ensemble (KPI globaux)
# ==========================================================
@router.get("/overview", summary="Vue d’ensemble globale du dashboard")
def get_overview(db: Session = Depends(get_db)):
    """
    Vue d’ensemble : totaux + top 3 produits.
    Donne :
     - le CA total
     - la marge totale
     - le taux de marge
     - les 3 meilleurs produits
    """
    try:
        totals = db.execute(text("SELECT * FROM dashboard_totals;")).mappings().first()
        if not totals:
            raise HTTPException(404, "Pas de données disponibles.")

        # 🔄 Correction : total_sales au lieu de real_revenue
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
                {"product": row["product_name"], "sales": float(row["sales"] or 0.0)}
                for row in top_products
            ],
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Erreur SQL (overview) : {e}")


# ==========================================================
# 5️⃣ Healthcheck rapide du dashboard
# ==========================================================
@router.get("/health", summary="Healthcheck des vues SQL du dashboard")
def dashboard_health(db: Session = Depends(get_db)):
    """Vérifie que les vues du dashboard existent et sont accessibles."""
    try:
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
    except Exception as e:
        raise HTTPException(500, f"Erreur lors du healthcheck dashboard : {e}")


# ==========================================================
# 6️⃣ Évolution CA réel vs prévision (dashboard_forecast_trend)
# ==========================================================
@router.get("/trend", summary="Évolution CA réel vs prévisionné (30 derniers jours)")
def get_forecast_trend(db: Session = Depends(get_db)):
    """Retourne l’évolution quotidienne du CA réel comparé aux prévisions."""
    try:
        rows = db.execute(
            text("SELECT * FROM dashboard_forecast_trend ORDER BY trend_date ASC;")
        ).mappings().all()
        return {"count": len(rows), "trend": [dict(row) for row in rows]}
    except Exception as e:
        raise HTTPException(500, f"Erreur SQL (dashboard_forecast_trend) : {e}")
