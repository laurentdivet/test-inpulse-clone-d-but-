#!/usr/bin/env python3
"""
Script de logging des exécutions du pipeline (Inpulse-AI Clone).

Insère une ligne dans la table pipeline_runs avec :
- run_type (nightly/hourly/manual/refresh_views)
- status (OK/FAIL/RUNNING)
- started_at / finished_at
- durée en secondes
- fichier de log associé
"""

import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy.orm import Session

# === Configuration du chemin d’accès aux modules ===
sys.path.append(os.path.join(os.path.dirname(__file__), "../.."))

from backend.db import SessionLocal  # ✅ Import stable
from backend.models.pipeline_run import PipelineRun  # ✅ Modèle exact

# Charger les variables d'environnement (.env)
load_dotenv()


def log_pipeline(run_type: str, status: str, started_at: str, finished_at: str, log_file: str):
    """Insère un enregistrement dans la table pipeline_runs"""
    db: Session = SessionLocal()
    try:
        # --- Conversion ISO8601 → datetime ---
        start_dt = datetime.fromisoformat(started_at)
        end_dt = datetime.fromisoformat(finished_at)
        duration = round((end_dt - start_dt).total_seconds(), 2)

        # --- Vérification du chemin du log ---
        log_path = log_file if os.path.exists(log_file) else os.path.abspath(log_file)

        # --- Création et insertion du record ---
        record = PipelineRun(
            run_type=run_type,
            status=status,
            started_at=start_dt,
            finished_at=end_dt,
            duration_seconds=duration,
            log_file=log_path,
            triggered_by="manual",
        )

        db.add(record)
        db.commit()
        print(f"✅ Pipeline log inséré : {run_type} → {status} ({duration}s) → {log_path}")

    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de l’insertion dans pipeline_runs : {e}")
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 6:
        print("❌ Usage : log_pipeline.py <run_type> <status> <started_at> <finished_at> <log_file>")
        print("   Exemple :")
        print("     python3 backend/scripts/log_pipeline.py nightly OK 2025-10-04T06:00:00 2025-10-04T06:00:12 logs/pipeline_nightly.log")
        sys.exit(1)

    # Récupération des arguments CLI
    run_type = sys.argv[1].upper().strip()        # NIGHTLY / HOURLY / MANUAL / REFRESH_VIEWS
    status = sys.argv[2].upper().strip()          # OK / FAIL / RUNNING
    started_at = sys.argv[3]                      # ISO: 2025-10-04T06:00:00
    finished_at = sys.argv[4]
    log_file = sys.argv[5]

    log_pipeline(run_type, status, started_at, finished_at, log_file)
