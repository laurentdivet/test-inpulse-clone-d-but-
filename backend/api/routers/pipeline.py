#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
API Pipeline - Inpulse-AI Clone
------------------------------------------------------------
Expose l’historique des exécutions du pipeline :
 - Historique complet (pipeline_runs)
 - Dernier run
 - Statistiques globales
============================================================
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.db import get_db

router = APIRouter(tags=["Pipeline"])

# ==========================================================
# 1️⃣ Historique des exécutions du pipeline
# ==========================================================
@router.get("/", summary="Historique des exécutions du pipeline")
async def list_pipeline_runs(
    limit: int = Query(20, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Retourne l’historique des exécutions du pipeline (table `pipeline_runs`).
    """
    try:
        rows = db.execute(text("""
            SELECT
                id,
                run_type,
                status,
                triggered_by,
                start_time,
                end_time,
                TIMESTAMPDIFF(SECOND, start_time, end_time) AS duration_sec
            FROM pipeline_runs
            ORDER BY start_time DESC
            LIMIT :limit OFFSET :offset;
        """), {"limit": limit, "offset": offset}).mappings().all()

        return {"count": len(rows), "runs": [dict(row) for row in rows]}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur SQL (list_pipeline_runs) : {str(e)}"
        )

# ==========================================================
# 2️⃣ Dernier run du pipeline
# ==========================================================
@router.get("/latest", summary="Dernier run du pipeline")
async def latest_pipeline_run(db: Session = Depends(get_db)):
    """
    Retourne les informations sur le dernier run exécuté du pipeline.
    """
    try:
        run = db.execute(text("""
            SELECT
                id,
                run_type,
                status,
                triggered_by,
                start_time,
                end_time,
                TIMESTAMPDIFF(SECOND, start_time, end_time) AS duration_sec
            FROM pipeline_runs
            ORDER BY start_time DESC
            LIMIT 1;
        """)).mappings().first()

        if not run:
            raise HTTPException(status_code=404, detail="Aucun run trouvé.")

        return {"latest_run": dict(run)}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur SQL (latest_pipeline_run) : {str(e)}"
        )

# ==========================================================
# 3️⃣ Statistiques globales du pipeline
# ==========================================================
@router.get("/stats", summary="Statistiques globales du pipeline")
async def pipeline_stats(db: Session = Depends(get_db)):
    """
    Calcule des statistiques globales sur les exécutions du pipeline :
      - Nombre total de runs
      - Durée moyenne
      - Taux de réussite (%)
      - Dernier échec
    """
    try:
        stats = db.execute(text("""
            SELECT
                COUNT(*) AS total_runs,
                AVG(TIMESTAMPDIFF(SECOND, start_time, end_time)) AS avg_duration_sec,
                SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) AS success_count,
                MAX(CASE WHEN status != 'success' THEN start_time ELSE NULL END) AS last_failure
            FROM pipeline_runs;
        """)).mappings().first()

        if not stats or stats["total_runs"] == 0:
            raise HTTPException(status_code=404, detail="Aucune exécution enregistrée.")

        success_rate = (stats["success_count"] / stats["total_runs"]) * 100 if stats["total_runs"] else 0

        return {
            "total_runs": int(stats["total_runs"] or 0),
            "avg_duration_sec": float(stats["avg_duration_sec"] or 0),
            "success_rate": round(success_rate, 2),
            "last_failure": (
                stats["last_failure"].isoformat()
                if stats["last_failure"] else None
            )
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur SQL (pipeline_stats) : {str(e)}"
        )
