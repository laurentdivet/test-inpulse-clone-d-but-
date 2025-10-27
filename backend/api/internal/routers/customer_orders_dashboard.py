#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Routeur API : Customer Orders Dashboard (Délice’Go v13.4 FULL STABLE ✅)
------------------------------------------------------------
Expose les vues SQL agrégées des commandes clients en lecture seule.

Vues utilisées :
 - view_customer_orders_dashboard
 - view_customer_orders_by_store
 - view_customer_orders_by_item

Endpoints :
   • GET /api/internal/customer-orders/summary
   • GET /api/internal/customer-orders/by-store
   • GET /api/internal/customer-orders/by-item
   • GET /api/internal/customer-orders/export-csv
   • GET /api/internal/customer-orders/health

Ces endpoints alimentent :
 - le Dashboard Plotly Dash "Customer Orders"
 - le back-office analytique Délice’Go
 - l’export CSV consolidé
============================================================
"""

from __future__ import annotations
import io
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.db import get_db

router = APIRouter(
    prefix="/api/internal/customer-orders",
    tags=["Customer Orders Dashboard"],
    responses={404: {"description": "Not Found"}},
)

# ============================================================
# 1️⃣ Synthèse globale
# ============================================================
@router.get("/summary")
def get_customer_orders_summary(db: Session = Depends(get_db)):
    """Retourne la synthèse globale des commandes clients."""
    try:
        query = text("SELECT * FROM view_customer_orders_dashboard;")
        result = db.execute(query).mappings().first()
        if not result:
            return JSONResponse(content={"message": "Aucune donnée disponible"}, status_code=200)

        return {
            "total_orders": int(result.get("total_orders_global", 0)),
            "total_customers": int(result.get("total_customers_global", 0)),
            "total_revenue": round(float(result.get("total_revenue_global", 0.0)), 2),
            "avg_order_value": round(float(result.get("avg_order_value_global", 0.0)), 2),
            "first_order_date": str(result.get("first_order_date")) if result.get("first_order_date") else None,
            "last_order_date": str(result.get("last_order_date")) if result.get("last_order_date") else None,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"💥 Erreur lecture summary : {e}")


# ============================================================
# 2️⃣ Répartition par magasin
# ============================================================
@router.get("/by-store")
def get_customer_orders_by_store(db: Session = Depends(get_db)):
    """Retourne la répartition des commandes par magasin."""
    try:
        query = text("SELECT * FROM view_customer_orders_by_store;")
        rows = db.execute(query).mappings().all()
        return [
            {
                "store_id": r.get("store_id"),
                "store_name": r.get("store_name"),
                "total_orders": int(r.get("total_orders", 0)),
                "unique_customers": int(r.get("unique_customers", 0)),
                "total_revenue": round(float(r.get("total_revenue", 0.0)), 2),
                "avg_order_value": round(float(r.get("avg_order_value", 0.0)), 2),
                "first_order_date": str(r.get("first_order_date")) if r.get("first_order_date") else None,
                "last_order_date": str(r.get("last_order_date")) if r.get("last_order_date") else None,
            }
            for r in rows
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"💥 Erreur lecture by-store : {e}")


# ============================================================
# 3️⃣ Répartition par produit
# ============================================================
@router.get("/by-item")
def get_customer_orders_by_item(db: Session = Depends(get_db)):
    """Retourne la répartition des commandes par produit."""
    try:
        query = text("SELECT * FROM view_customer_orders_by_item;")
        rows = db.execute(query).mappings().all()
        return [
            {
                "menu_item_id": r.get("menu_item_id"),
                "menu_item_name": r.get("menu_item_name"),
                "category": r.get("category"),
                "total_qty_sold": int(r.get("total_qty_sold", 0)),
                "total_revenue": round(float(r.get("total_revenue", 0.0)), 2),
                "total_orders": int(r.get("total_orders", 0)),
                "unique_customers": int(r.get("unique_customers", 0)),
                "last_order_date": str(r.get("last_order_date")) if r.get("last_order_date") else None,
            }
            for r in rows
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"💥 Erreur lecture by-item : {e}")


# ============================================================
# 4️⃣ Export CSV complet (toutes vues combinées)
# ============================================================
@router.get("/export-csv")
def export_customer_orders_csv(db: Session = Depends(get_db)):
    """
    Exporte les trois vues (summary, by-store, by-item)
    dans un seul fichier CSV téléchargeable.
    """
    try:
        def _query(view: str):
            """Retourne le contenu brut d’une vue SQL."""
            return [dict(r) for r in db.execute(text(f"SELECT * FROM {view};")).mappings().all()]

        data_summary = _query("view_customer_orders_dashboard")
        data_store = _query("view_customer_orders_by_store")
        data_item = _query("view_customer_orders_by_item")

        sections = []
        if data_summary:
            df_summary = pd.DataFrame(data_summary)
            df_summary.insert(0, "Section", "Summary")
            sections.append(df_summary)
        if data_store:
            df_store = pd.DataFrame(data_store)
            df_store.insert(0, "Section", "By Store")
            sections.append(df_store)
        if data_item:
            df_item = pd.DataFrame(data_item)
            df_item.insert(0, "Section", "By Item")
            sections.append(df_item)

        if not sections:
            raise HTTPException(status_code=404, detail="Aucune donnée disponible à exporter.")

        df_final = pd.concat(sections, ignore_index=True)
        buffer = io.StringIO()
        df_final.to_csv(buffer, index=False)
        buffer.seek(0)

        filename = f"customer_orders_export_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv"
        headers = {"Content-Disposition": f"attachment; filename={filename}"}

        return StreamingResponse(
            iter([buffer.getvalue()]),
            media_type="text/csv",
            headers=headers,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"💥 Erreur export CSV : {e}")


# ============================================================
# 5️⃣ Healthcheck
# ============================================================
@router.get("/health")
def healthcheck():
    """Vérifie la disponibilité du module Customer Orders Dashboard."""
    return {
        "status": "ok",
        "module": "customer_orders_dashboard",
        "version": "13.4",
    }
