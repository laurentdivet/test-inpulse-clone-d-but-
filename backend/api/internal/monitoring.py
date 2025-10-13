#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📡 Router : Monitoring du pipeline
------------------------------------------------------------
Expose les endpoints de supervision :
 - /monitoring/pipeline/status  → état global et historique
 - /monitoring/pipeline/last    → dernier run par type
============================================================
"""

import os
import json
import logging
from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from backend.db import get_engine

# ============================================================
# ⚙️ Configuration
# ============================================================
router = APIRouter(prefix="/monitoring", tags=["Monitoring"])
logger = logging.getLogger(__name__)

EXPORT_PATH = os.path.join("backend", "exports", "pipeline_status_report.json")


# ============================================================
# 🧠 Utilitaires internes
# ============================================================

def load_last_report() -> dict:
    """
    Charge le dernier rapport JSON exporté par monitor_pipeline_status.py.
    Lève FileNotFoundError si le fichier est absent.
    """
    if not os.path.exists(EXPORT_PATH):
        raise FileNotFoundError(f"Rapport introuvable : {EXPORT_PATH}")

    try:
        with open(EXPORT_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Erreur JSON dans {EXPORT_PATH}: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Impossible de lire le rapport : {e}")


def generate_fallback_report() -> dict:
    """
    Génère un rapport synthétique à la volée depuis la table pipeline_runs,
    utilisé si le fichier d’export est manquant.
    """
    engine = get_engine()
    with engine.connect() as conn:
        summary_sql = text("""
            SELECT
                run_type,
                COUNT(*) AS total_runs,
                SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END) AS success_count,
                SUM(CASE WHEN status = 'FAILED' THEN 1 ELSE 0 END) AS fail_count,
                ROUND(AVG(duration_seconds), 2) AS avg_duration,
                MAX(start_time) AS last_run_time,
                MAX(status) AS last_status
            FROM pipeline_runs
            GROUP BY run_type
            ORDER BY run_type;
        """)

        summary_rows = conn.execute(summary_sql).mappings().all()
        total_runs = sum(r["total_runs"] for r in summary_rows) if summary_rows else 0

        return {
            "generated_at": None,
            "source": "database_fallback",
            "global_stats": {
                "total_runs": total_runs,
                "success": sum(r["success_count"] or 0 for r in summary_rows),
                "failed": sum(r["fail_count"] or 0 for r in summary_rows),
                "success_rate": round(
                    (sum(r["success_count"] or 0 for r in summary_rows) / total_runs) * 100, 2
                ) if total_runs else 0.0,
            },
            "per_type": [dict(r) for r in summary_rows],
            "recent_runs": [],
        }


# ============================================================
# 🧾 Routes
# ============================================================

@router.get("/pipeline/status")
def get_pipeline_status():
    """
    🔎 Retourne le rapport complet du pipeline.
    - Lecture du fichier JSON exporté.
    - Si absent → génération directe depuis la DB.
    """
    try:
        if os.path.exists(EXPORT_PATH):
            report = load_last_report()
            report["source"] = "export_file"
            return report
        else:
            logger.warning("⚠️ Rapport pipeline_status_report.json absent → fallback DB")
            return generate_fallback_report()
    except FileNotFoundError:
        return generate_fallback_report()
    except Exception as e:
        logger.error(f"Erreur dans get_pipeline_status : {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipeline/last")
def get_last_runs():
    """
    🔁 Retourne le dernier run pour chaque type de pipeline.
    """
    try:
        engine = get_engine()
        with engine.connect() as conn:
            sql = text("""
                SELECT p1.*
                FROM pipeline_runs p1
                INNER JOIN (
                    SELECT run_type, MAX(id) AS max_id
                    FROM pipeline_runs
                    GROUP BY run_type
                ) AS p2
                ON p1.id = p2.max_id
                ORDER BY p1.run_type;
            """)
            rows = conn.execute(sql).mappings().all()

        if not rows:
            raise HTTPException(status_code=404, detail="Aucun run détecté dans pipeline_runs.")

        return {
            "count": len(rows),
            "runs": [dict(r) for r in rows],
            "source": "database_query",
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des derniers runs : {e}")
        raise HTTPException(status_code=500, detail=str(e))
