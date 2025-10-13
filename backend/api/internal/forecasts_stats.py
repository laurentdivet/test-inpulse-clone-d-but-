#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
API Forecasts Stats - Inpulse-AI Clone (Phase 7 Stable)
------------------------------------------------------------
Expose les indicateurs agrégés liés aux prévisions de ventes :
 - Quantité totale prédite
 - Chiffre d'affaires total prédit
 - Nombre de lignes de prévision
 - Première / dernière date prévisionnelle
============================================================
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime
from backend.db import get_db

# ============================================================
# 🔧 Initialisation du router
# ============================================================
# ❌ On retire le prefix interne "/api/forecasts"
# car main.py ajoute déjà prefix="/api/forecasts"
router = APIRouter(tags=["Forecasts Stats"])

# ============================================================
# 📊 Route : Statistiques globales
# ============================================================
@router.get("/stats", summary="Statistiques globales des prévisions")
def get_forecast_stats(db: Session = Depends(get_db)):
    """
    Retourne les indicateurs globaux calculés à partir de la table `sales_forecasts`.
    """
    try:
        query = text("""
            SELECT
                COUNT(*) AS total_rows,
                SUM(COALESCE(predicted_qty, 0)) AS total_predicted_qty,
                SUM(COALESCE(predicted_revenue, 0)) AS total_predicted_revenue,
                MIN(forecast_date) AS first_forecast_date,
                MAX(forecast_date) AS last_forecast_date
            FROM sales_forecasts;
        """)
        result = db.execute(query).mappings().first()

        # === Cas : aucune donnée ===
        if not result or result["total_rows"] == 0:
            return {
                "status": "empty",
                "message": "Aucune donnée de prévision disponible.",
                "total_rows": 0,
                "total_predicted_qty": 0.0,
                "total_predicted_revenue": 0.0,
                "first_forecast_date": None,
                "last_forecast_date": None,
                "data_source": "sales_forecasts",
                "generated_at": datetime.utcnow().isoformat(),
            }

        # === Formatage du résultat ===
        return {
            "status": "ok",
            "message": "Statistiques calculées avec succès.",
            "total_rows": int(result["total_rows"] or 0),
            "total_predicted_qty": float(result["total_predicted_qty"] or 0.0),
            "total_predicted_revenue": float(result["total_predicted_revenue"] or 0.0),
            "first_forecast_date": (
                str(result["first_forecast_date"])
                if result["first_forecast_date"]
                else None
            ),
            "last_forecast_date": (
                str(result["last_forecast_date"])
                if result["last_forecast_date"]
                else None
            ),
            "data_source": "sales_forecasts",
            "generated_at": datetime.utcnow().isoformat(),
        }

    except Exception as e:
        raise HTTPException(500, f"Erreur SQL (forecast_stats) : {e}")
