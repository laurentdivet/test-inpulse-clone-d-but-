#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
API Pipeline Stats - Inpulse-AI Clone
------------------------------------------------------------
Expose les statistiques globales sur les exécutions du pipeline :
 - Total des runs
 - Taux de succès
 - Durée moyenne (secondes)
 - Dernier échec enregistré
============================================================
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.db import get_db

router = APIRouter(tags=["Pipeline Stats"])

# ==========================================================
# 1️⃣ Statistiques globales du pipeline
# ==========================================================
@router.get("/stats", summary="Statistiques globales des exécutions du pipeline")
async def get_pipeline_stats(db: Session = Depends(get_db)):
    """
    Retourne les indicateurs agrégés de la table `pipeline_runs`.
    """
    try:
        # === Vérifie si la table pipeline_runs existe
        table_check = db.execute(text("""
            SELECT COUNT(*) 
            FROM information_schema.tables 
            WHERE table_schema = DATABASE() 
              AND table_name = 'pipeline_runs';
        """)).scalar()

        if not table_check:
            raise HTTPException(status_code=404, detail="Table pipeline_runs introuvable.")

        # === Statistiques agrégées
        stats = db.execute(text("""
            SELECT 
                COUNT(*) AS total_runs,
                SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) AS total_success,
                AVG(TIMESTAMPDIFF(SECOND, start_time, end_time)) AS avg_duration_sec,
                MAX(CASE WHEN status = 'failed' THEN end_time END) AS last_failure
            FROM pipeline_runs;
        """)).mappings().first()

        total_runs = int(stats["total_runs"] or 0)
        total_success = int(stats["total_success"] or 0)
        success_rate = (total_success / total_runs * 100) if total_runs > 0 else 0
        avg_duration_sec = float(stats["avg_duration_sec"] or 0.0)
        last_failure = str(stats["last_failure"]) if stats["last_failure"] else None

        return {
            "total_runs": total_runs,
            "success_rate": round(success_rate, 2),
            "avg_duration_sec": round(avg_duration_sec, 1),
            "last_failure": last_failure,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur SQL (pipeline_stats): {str(e)}"
        )
