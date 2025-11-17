#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Routeur API : Customer Orders Dashboard (v13.3 STABLE)
------------------------------------------------------------
Expose des endpoints en lecture seule basés sur les vues SQL :

Vues utilisées :
 - view_customer_orders_summary
 - view_customer_orders_by_store
 - view_customer_orders_by_item

Endpoints :
   • GET /api/internal/customer-orders/summary
   • GET /api/internal/customer-orders/by-store
   • GET /api/internal/customer-orders/by-item
   • GET /api/internal/customer-orders/export-csv
   • GET /api/internal/customer-orders/health

Caractéristiques :
 - Aucun 500 quand la base est vide
 - Valeurs par défaut si aucune donnée
 - 🔒 Routes protégées via JWT (get_current_user)
============================================================
"""

from __future__ import annotations
import io
from typing import Any, Dict, List, Optional

import pandas as pd
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

# ============================================================
# 🔐 Sécurité & Base de données
# ============================================================
from backend.core.security import get_current_user
from backend.db import get_db

# ============================================================
# 🚀 Initialisation du routeur interne
# ============================================================
router = APIRouter(
    prefix="/api/internal/customer-orders",
    tags=["Internal • Customer Orders"],
    dependencies=[Depends(get_current_user)],  # 🔒 Protection JWT globale
    responses={404: {"description": "Not Found"}},
)


# ============================================================
# 🔧 Helpers SQL
# ============================================================
def _fetch_one(db: Session, sql: str) -> Optional[Dict[str, Any]]:
    """Retourne un seul enregistrement (dict) ou None."""
    row = db.execute(text(sql)).mappings().first()
    return dict(row) if row else None


def _fetch_all(db: Session, sql: str) -> List[Dict[str, Any]]:
    """Retourne une liste de dicts (0..n lignes)."""
    rows = db.execute(text(sql)).mappings().all()
    return [dict(r) for r in rows] if rows else []


# ============================================================
# 1️⃣ Synthèse globale
# ============================================================
@router.get("/summary")
def get_customer_orders_summary(db: Session = Depends(get_db)):
    """
    Retourne la synthèse globale des commandes.
    Source : view_customer_orders_summary
    """
    try:
        row = _fetch_one(db, "SELECT * FROM view_customer_orders_summary LIMIT 1")
        if not row:
            # Base vide : valeurs par défaut
            return {
                "total_orders": 0,
                "total_customers": 0,
                "total_revenue": 0.0,
                "avg_order_value": 0.0,
                "first_order_date": None,
                "last_order_date": None,
            }

        total_orders = int(row.get("total_orders") or 0)
        total_customers = int(row.get("total_customers") or 0)
        total_revenue = float(row.get("total_revenue") or 0.0)
        avg_order_value = float(row.get("avg_order_value") or 0.0)

        if avg_order_value == 0.0 and total_orders > 0:
            avg_order_value = round(total_revenue / total_orders, 2)

        return {
            "total_orders": total_orders,
            "total_customers": total_customers,
            "total_revenue": round(total_revenue, 2),
            "avg_order_value": round(avg_order_value, 2),
            "first_order_date": (
                str(row.get("first_order_date")) if row.get("first_order_date") else None
            ),
            "last_order_date": (
                str(row.get("last_order_date")) if row.get("last_order_date") else None
            ),
        }
    except Exception as e:
        return JSONResponse(
            status_code=200,
            content={
                "total_orders": 0,
                "total_customers": 0,
                "total_revenue": 0.0,
                "avg_order_value": 0.0,
                "first_order_date": None,
                "last_order_date": None,
                "warning": f"summary_fallback: {e}",
            },
        )


# ============================================================
# 2️⃣ Répartition par magasin
# ============================================================
@router.get("/by-store")
def get_customer_orders_by_store(db: Session = Depends(get_db)):
    """
    Répartition des commandes par magasin.
    Source : view_customer_orders_by_store
    """
    try:
        rows = _fetch_all(db, "SELECT * FROM view_customer_orders_by_store")
        return [
            {
                "store_id": r.get("store_id"),
                "store_name": r.get("store_name"),
                "total_orders": int(r.get("total_orders") or 0),
                "unique_customers": int(r.get("unique_customers") or 0),
                "total_revenue": round(float(r.get("total_revenue") or 0.0), 2),
                "avg_order_value": round(float(r.get("avg_order_value") or 0.0), 2),
                "first_order_date": (
                    str(r.get("first_order_date")) if r.get("first_order_date") else None
                ),
                "last_order_date": (
                    str(r.get("last_order_date")) if r.get("last_order_date") else None
                ),
            }
            for r in rows
        ]
    except Exception:
        return []


# ============================================================
# 3️⃣ Répartition par produit
# ============================================================
@router.get("/by-item")
def get_customer_orders_by_item(db: Session = Depends(get_db)):
    """
    Répartition des commandes par produit.
    Source : view_customer_orders_by_item
    """
    try:
        rows = _fetch_all(db, "SELECT * FROM view_customer_orders_by_item")
        result = []
        for r in rows:
            # Support multiple possible column names coming from different view versions
            item_name = r.get("item_name") or r.get("menu_item_name") or r.get("menu_item")
            total_qty = int(r.get("total_quantity") or r.get("total_qty_sold") or r.get("total_qty") or 0)
            total_spent = round(float(r.get("total_spent") or r.get("total_revenue") or 0.0), 2)
            result.append({
                "menu_item_id": r.get("menu_item_id"),
                # Keep backward-compatible key expected by tests
                "item_name": item_name,
                "menu_item_name": item_name,
                "category": r.get("category"),
                "total_quantity": total_qty,
                "total_qty_sold": total_qty,
                "total_spent": total_spent,
                "total_revenue": total_spent,
                "total_orders": int(r.get("total_orders") or 0),
                "unique_customers": int(r.get("unique_customers") or 0),
                "last_order_date": (
                    str(r.get("last_order_date")) if r.get("last_order_date") else None
                ),
            })

        return result
    except Exception:
        return []


# ============================================================
# 4️⃣ Export CSV
# ============================================================
@router.get("/export-csv")
def export_customer_orders_csv(db: Session = Depends(get_db)):
    """
    Exporte summary + by-store + by-item dans un CSV unique.
    """
    try:
        data_summary = _fetch_all(db, "SELECT * FROM view_customer_orders_summary")
        data_store = _fetch_all(db, "SELECT * FROM view_customer_orders_by_store")
        data_item = _fetch_all(db, "SELECT * FROM view_customer_orders_by_item")

        sections: list[pd.DataFrame] = []
        if data_summary:
            df = pd.DataFrame(data_summary)
            df.insert(0, "Section", "Summary")
            sections.append(df)
        if data_store:
            df = pd.DataFrame(data_store)
            df.insert(0, "Section", "By Store")
            sections.append(df)
        if data_item:
            df = pd.DataFrame(data_item)
            df.insert(0, "Section", "By Item")
            sections.append(df)

        buffer = io.StringIO()
        if sections:
            pd.concat(sections, ignore_index=True).to_csv(buffer, index=False)
        else:
            pd.DataFrame(columns=["Section"]).to_csv(buffer, index=False)
        buffer.seek(0)

        filename = f"customer_orders_export_{pd.Timestamp.now():%Y%m%d_%H%M%S}.csv"
        return StreamingResponse(
            iter([buffer.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )
    except Exception:
        buffer = io.StringIO()
        pd.DataFrame(columns=["Section"]).to_csv(buffer, index=False)
        buffer.seek(0)
        return StreamingResponse(
            iter([buffer.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=customer_orders_export_error.csv"},
        )


# ============================================================
# 5️⃣ Healthcheck
# ============================================================
@router.get("/health")
def healthcheck():
    """Simple vérification du module."""
    return {"status": "ok", "module": "customer_orders_dashboard", "version": "13.3"}
