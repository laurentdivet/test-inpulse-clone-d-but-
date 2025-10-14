#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
API Forecasts - Inpulse-AI Clone
------------------------------------------------------------
Expose les prévisions de ventes détaillées :
 - Liste paginée des prévisions (sales_forecasts)
 - Dernière prévision disponible
============================================================
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.db import get_db  # ✅ import absolu cohérent avec backend.main

router = APIRouter(tags=["Forecasts"])

# ==========================================================
# 1️⃣ Liste paginée des prévisions disponibles
# ==========================================================
@router.get("/", summary="Liste paginée des prévisions disponibles")
async def list_forecasts(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Retourne la liste paginée des prévisions de ventes (sales_forecasts).
    """
    try:
        rows = db.execute(text("""
            SELECT
                id,
                store_id,
                menu_item_id,
                forecast_date,
                predicted_qty,
                predicted_revenue,
                model_version,
                created_at,
                updated_at
            FROM sales_forecasts
            ORDER BY forecast_date DESC, created_at DESC
            LIMIT :limit OFFSET :offset;
        """), {"limit": limit, "offset": offset}).mappings().all()

        return {"count": len(rows), "forecasts": [dict(row) for row in rows]}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur SQL (list_forecasts) : {str(e)}"
        )

# ==========================================================
# 2️⃣ Dernière prévision générée
# ==========================================================
@router.get("/latest", summary="Dernières prévisions générées")
async def latest_forecasts(db: Session = Depends(get_db)):
    """
    Retourne les prévisions les plus récentes selon la date de prévision.
    """
    try:
        # 1. On récupère la dernière date de prévision disponible
        latest_date = db.execute(text("""
            SELECT MAX(forecast_date) AS last_date FROM sales_forecasts;
        """)).mappings().first()

        if not latest_date or not latest_date["last_date"]:
            raise HTTPException(status_code=404, detail="Aucune prévision disponible.")

        # 2. On récupère toutes les lignes correspondantes à cette date
        rows = db.execute(text("""
            SELECT
                id,
                store_id,
                menu_item_id,
                forecast_date,
                predicted_qty,
                predicted_revenue,
                model_version,
                created_at,
                updated_at
            FROM sales_forecasts
            WHERE forecast_date = :d
            ORDER BY predicted_revenue DESC
            LIMIT 100;
        """), {"d": latest_date["last_date"]}).mappings().all()

        return {
            "forecast_date": str(latest_date["last_date"]),
            "count": len(rows),
            "forecasts": [dict(row) for row in rows]
        }

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Erreur SQL (latest_forecasts) : {str(e)}"
        )
