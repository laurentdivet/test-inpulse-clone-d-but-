#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
⚙️ Router : Pipeline API (v10.8.3)
------------------------------------------------------------
Expose les informations du pipeline de prévisions :
 - historique des exécutions (pipeline_runs)
 - état du dernier run
 - déclenchement manuel du pipeline
============================================================
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.db import get_db
import subprocess

router = APIRouter()


# ============================================================
# 🧩 /api/pipeline/runs
# ============================================================
@router.get("/runs", tags=["pipeline"])
def list_pipeline_runs(
    db: Session = Depends(get_db),
    limit: int = Query(20, ge=1, le=200)
):
    """Retourne les dernières exécutions du pipeline."""
    rows = db.execute(
        text(f"""
        SELECT id, run_type, status, start_time, end_time, duration_sec, total_predictions
        FROM pipeline_runs
        ORDER BY start_time DESC
        LIMIT {limit}
        """)
    ).mappings().all()
    return list(rows)


# ============================================================
# 🧩 /api/pipeline/last
# ============================================================
@router.get("/last", tags=["pipeline"])
def get_last_run(db: Session = Depends(get_db)):
    """Retourne la dernière exécution du pipeline."""
    result = db.execute(
        text("""
        SELECT *
        FROM pipeline_runs
        ORDER BY start_time DESC
        LIMIT 1
        """)
    ).mappings().first()
    return dict(result or {})


# ============================================================
# 🧩 /api/pipeline/run (déclenchement manuel)
# ============================================================
@router.post("/run", tags=["pipeline"])
def trigger_pipeline(run_type: str = Query("manual", max_length=20)):
    """
    Déclenche manuellement l'exécution du pipeline via run_pipeline.py.
    """
    try:
        result = subprocess.run(
            ["python3", "backend/scripts/run_pipeline.py", "--type", run_type],
            capture_output=True,
            text=True,
        )
        success = result.returncode == 0
        return {
            "status": "success" if success else "error",
            "run_type": run_type,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}
