#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🩺 Router : Monitoring API (v10.8.3)
------------------------------------------------------------
Surveille la santé globale du backend :
 - Statut de la base de données
 - Dernier run du pipeline
 - Statut des cron jobs et logs
============================================================
"""

import os
import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.db import get_db, check_connection

router = APIRouter()


# ============================================================
# 🧩 /api/monitoring/health
# ============================================================
@router.get("/health", tags=["monitoring"])
def monitoring_health(db: Session = Depends(get_db)):
    """Vérifie la connexion DB et la disponibilité des composants clés."""
    db_ok = check_connection()
    result = db.execute(text("SELECT COUNT(*) AS cnt FROM pipeline_runs")).mappings().first()
    total_runs = result["cnt"] if result else 0
    return {
        "status": "ok" if db_ok else "error",
        "database": "connected" if db_ok else "unreachable",
        "pipeline_runs": total_runs,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
    }


# ============================================================
# 🧩 /api/monitoring/last-run
# ============================================================
@router.get("/last-run", tags=["monitoring"])
def last_pipeline_run(db: Session = Depends(get_db)):
    """Retourne les informations sur le dernier run du pipeline."""
    result = db.execute(text("""
        SELECT id, run_type, status, start_time, end_time, duration_sec, total_predictions
        FROM pipeline_runs
        ORDER BY start_time DESC
        LIMIT 1
    """)).mappings().first()
    return dict(result or {})


# ============================================================
# 🧩 /api/monitoring/logs
# ============================================================
@router.get("/logs", tags=["monitoring"])
def get_recent_logs(limit: int = 20):
    """
    Retourne les dernières lignes du fichier de log du pipeline.
    """
    log_path = "backend/logs/pipeline.log"
    if not os.path.exists(log_path):
        return {"status": "error", "message": "Fichier de log introuvable."}

    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()[-limit:]

    return {"status": "ok", "path": log_path, "lines": lines}
