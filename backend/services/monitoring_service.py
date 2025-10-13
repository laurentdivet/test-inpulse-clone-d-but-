#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧠 Service : monitoring_service.py
------------------------------------------------------------
Vérifie la santé du système :
 - Connexion MySQL
 - Derniers PipelineRuns (nightly / hourly)
 - Cron logs récents
 - Taille / âge des logs
============================================================
"""

import os
import time
from datetime import datetime, timedelta
from sqlalchemy import text
from backend.db import SessionLocal
from backend.models.pipeline_run import PipelineRun


def _check_db_connection():
    """Test rapide de connexion à la base."""
    try:
        with SessionLocal() as session:
            session.execute(text("SELECT 1"))
        return "ok"
    except Exception as e:
        return f"error: {e}"


def _get_last_pipeline_run():
    """Retourne la dernière exécution réussie du pipeline."""
    try:
        with SessionLocal() as session:
            last_run = (
                session.query(PipelineRun)
                .filter(PipelineRun.status == "success")
                .order_by(PipelineRun.ended_at.desc())
                .first()
            )
            if not last_run:
                return None
            return {
                "type": last_run.run_type,
                "ended_at": last_run.ended_at.isoformat(),
                "duration": last_run.duration_seconds,
            }
    except Exception:
        return None


def _check_cron_health():
    """
    Vérifie la santé des crons en lisant les fichiers logs.
    On considère que chaque cron écrit un log du type :
    backend/logs/cron_run_<type>.log
    """
    cron_dir = os.path.join("backend", "logs")
    expected = {
        "hourly": "cron_run_hourly.log",
        "nightly": "cron_run_nightly.log",
        "refresh": "cron_run_refresh.log",
    }
    now = datetime.now()
    cron_status = {}

    for key, filename in expected.items():
        path = os.path.join(cron_dir, filename)
        if not os.path.exists(path):
            cron_status[key] = "missing"
            continue

        mtime = datetime.fromtimestamp(os.path.getmtime(path))
        delta = now - mtime
        if key == "hourly" and delta > timedelta(hours=2):
            cron_status[key] = f"late ({delta})"
        elif key == "nightly" and delta > timedelta(hours=26):
            cron_status[key] = f"late ({delta})"
        else:
            cron_status[key] = "ok"

    # Si un seul cron est KO → statut global = error
    overall = "ok" if all(v == "ok" for v in cron_status.values()) else "error"
    return overall, cron_status


def get_system_status(start_time: float):
    """Assemble toutes les vérifications dans un dict JSON."""
    db_status = _check_db_connection()
    last_run = _get_last_pipeline_run()
    cron_health, cron_details = _check_cron_health()

    uptime_seconds = time.time() - start_time
    uptime = timedelta(seconds=int(uptime_seconds))

    # En attendant les vraies alertes (via table alert_logs)
    pending_alerts = 0

    return {
        "db_status": db_status,
        "last_pipeline_run": last_run,
        "cron_health": cron_health,
        "cron_details": cron_details,
        "pending_alerts": pending_alerts,
        "uptime": str(uptime),
        "timestamp": datetime.now().isoformat(),
    }
