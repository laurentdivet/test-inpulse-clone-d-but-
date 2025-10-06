#!/usr/bin/env python3
"""
==========================================================
 Script : backend/scripts/log_pipeline.py
----------------------------------------------------------
Journalise les exécutions du pipeline Inpulse-AI Clone
dans la table `pipeline_runs`.

Champs :
- run_type (nightly/hourly/manual/refresh_views)
- status (OK/FAIL/RUNNING)
- started_at / finished_at
- durée (en secondes)
- fichier de log associé
==========================================================
"""

import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, OperationalError

# === Préparer le PYTHONPATH dynamiquement ===
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if BACKEND_DIR not in sys.path:
    sys.path.append(BACKEND_DIR)

# === Charger les variables d'environnement ===
load_dotenv()

# === Imports internes (compatibles en CLI et via pipeline) ===
try:
    from db import SessionLocal
    from models.pipeline_run import PipelineRun
except ModuleNotFoundError:
    print("⚠️ Import relatif échoué — tentative de fallback absolu...")
    sys.path.append(os.path.abspath(os.path.join(BACKEND_DIR, "..")))
    from backend.db import SessionLocal
    from backend.models.pipeline_run import PipelineRun


# ==========================================================
# Fonction principale
# ==========================================================
def log_pipeline(run_type: str, status: str, started_at: str, finished_at: str, log_file: str):
    """Insère un enregistrement dans la table pipeline_runs"""
    db: Session = SessionLocal()
    try:
        # --- Conversion ISO8601 → datetime ---
        start_dt = datetime.fromisoformat(started_at)
        end_dt = datetime.fromisoformat(finished_at)
        duration = round((end_dt - start_dt).total_seconds(), 2)

        # --- Vérification du fichier log ---
        log_path = os.path.abspath(log_file)
        if not os.path.exists(log_path):
            print(f"⚠️ Log file non trouvé, chemin absolu utilisé : {log_path}")

        # --- Déterminer l'origine du déclenchement ---
        if "CI" in os.environ.get("RUN_CONTEXT", "").upper():
            triggered_by = "ci"
        elif "CRON" in os.environ.get("RUN_CONTEXT", "").upper():
            triggered_by = "cron"
        else:
            triggered_by = "manual"

        # --- Insertion ---
        record = PipelineRun(
            run_type=run_type,
            status=status,
            started_at=start_dt,
            finished_at=end_dt,
            duration_seconds=duration,
            log_file=log_path,
            triggered_by=triggered_by,
        )

        db.add(record)
        db.commit()
        print(f"✅ Log pipeline inséré : {run_type} → {status} ({duration}s) → {os.path.basename(log_file)}")

    except (OperationalError, SQLAlchemyError) as db_err:
        db.rollback()
        print(f"❌ Erreur SQLAlchemy : {db_err}")
    except Exception as e:
        db.rollback()
        print(f"💥 Erreur inattendue lors du log : {e}")
    finally:
        db.close()


# ==========================================================
# Entrée CLI
# ==========================================================
if __name__ == "__main__":
    if len(sys.argv) < 6:
        print("❌ Usage : log_pipeline.py <run_type> <status> <started_at> <finished_at> <log_file>")
        print("   Exemple :")
        print("     python3 backend/scripts/log_pipeline.py NIGHTLY OK 2025-10-04T06:00:00 2025-10-04T06:00:12 logs/pipeline_nightly.log")
        sys.exit(1)

    run_type = sys.argv[1].upper().strip()        # NIGHTLY / HOURLY / MANUAL / REFRESH_VIEWS
    status = sys.argv[2].upper().strip()          # OK / FAIL / RUNNING
    started_at = sys.argv[3]
    finished_at = sys.argv[4]
    log_file = sys.argv[5]

    log_pipeline(run_type, status, started_at, finished_at, log_file)
