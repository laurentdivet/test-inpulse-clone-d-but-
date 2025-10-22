#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Router : Pipeline Stats API (v10.8.3)
------------------------------------------------------------
Expose des statistiques agrégées sur les exécutions du pipeline :
 - Durée moyenne / max
 - Taux de succès
 - Volume de prévisions générées
============================================================
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.db import get_db

router = APIRouter()


# ============================================================
# 🧩 /api/pipeline/stats
# ============================================================
@router.get("/", tags=["pipeline_stats"])
def get_pipeline_stats(db: Session = Depends(get_db)):
    """
    Retourne des statistiques globales sur les exécutions du pipeline.
    """
    query = text("""
        SELECT
            COUNT(*) AS total_runs,
            SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) AS success_count,
            SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) AS failed_count,
            ROUND(AVG(duration_sec), 2) AS avg_duration,
            MAX(duration_sec) AS max_duration,
            ROUND(AVG(total_predictions), 2) AS avg_predictions
        FROM pipeline_runs
    """)
    stats = db.execute(query).mappings().first()
    if not stats:
        return {"total_runs": 0, "success_count": 0, "failed_count": 0}
    return dict(stats)


# ============================================================
# 🧩 /api/pipeline/stats/history
# ============================================================
@router.get("/history", tags=["pipeline_stats"])
def get_pipeline_history(db: Session = Depends(get_db), limit: int = 10):
    """
    Retourne l'historique récent des durées du pipeline.
    """
    query = text(f"""
        SELECT
            id, run_type, status, start_time, end_time, duration_sec, total_predictions
        FROM pipeline_runs
        ORDER BY start_time DESC
        LIMIT {limit}
    """)
    rows = db.execute(query).mappings().all()
    return list(rows)
