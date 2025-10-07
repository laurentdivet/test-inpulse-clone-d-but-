#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📜 Script : log_pipeline.py
--------------------------------------------------------------
Journalise les exécutions du pipeline Inpulse-AI Clone
dans la table `pipeline_runs`.

Champs principaux :
- run_type (nightly | hourly | manual | refresh_views)
- status (OK | FAIL | RUNNING)
- started_at / finished_at
- duration_seconds
- log_file (chemin complet)
- triggered_by (system | cron | ci | manual)

💡 Utilisation CLI :
    PYTHONPATH=. python3 backend/scripts/log_pipeline.py \
        nightly OK 2025-10-07T00:00:00 2025-10-07T00:01:12 backend/logs/pipeline_nightly.log
==============================================================
"""

import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, OperationalError

# ============================================================
# 🧩 Bloc d’en-tête standard (anti-doublon & imports robustes)
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if "backend" not in sys.modules:
    import backend  # noqa: F401

# ============================================================
# ⚙️ Chargement de l’environnement
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 📦 Imports internes
# ============================================================
try:
    from backend.db import SessionLocal
    from backend.models.pipeline_run import PipelineRun
except Exception as e:
    print(f"❌ Impossible d’importer les modules backend : {e}")
    sys.exit(1)

# ============================================================
# 🧾 Fonction principale
# ============================================================
def log_pipeline(run_type: str, status: str, started_at: str, finished_at: str, log_file: str) -> None:
    """
    Insère un enregistrement dans la table `pipeline_runs`.

    Args:
        run_type: Type d’exécution (nightly/hourly/manual/refresh_views)
        status: Statut final (OK/FAIL/RUNNING)
        started_at: Horodatage ISO8601 de début
        finished_at: Horodatage ISO8601 de fin
        log_file: Chemin vers le fichier de log généré
    """
    db: Session = SessionLocal()
    try:
        # --- Conversion ISO8601 vers datetime ---
        start_dt = datetime.fromisoformat(started_at)
        end_dt = datetime.fromisoformat(finished_at)
        duration = round((end_dt - start_dt).total_seconds(), 2)

        # --- Vérification du fichier log ---
        log_path = os.path.abspath(log_file)
        if not os.path.exists(log_path):
            print(f"⚠️  Fichier de log introuvable : {log_path}")

        # --- Détermination du contexte d’exécution ---
        env_ctx = os.environ.get("RUN_CONTEXT", "").upper()
        if "CI" in env_ctx:
            triggered_by = "ci"
        elif "CRON" in env_ctx:
            triggered_by = "cron"
        else:
            triggered_by = "manual"

        # --- Normalisation du statut ---
        status = status.upper().strip()
        if status not in ("OK", "FAIL", "RUNNING"):
            print(f"⚠️ Statut inconnu '{status}', remplacement par 'UNKNOWN'")
            status = "UNKNOWN"

        # --- Création de l’enregistrement ---
        record = PipelineRun(
            run_type=run_type.lower().strip(),
            status=status,
            started_at=start_dt,
            finished_at=end_dt,
            duration_seconds=duration,
            log_file=log_path,
            triggered_by=triggered_by,
        )

        db.add(record)
        db.commit()

        print("✅ Log pipeline enregistré avec succès :")
        print(f"   • Type      : {run_type}")
        print(f"   • Statut    : {status}")
        print(f"   • Début     : {started_at}")
        print(f"   • Fin       : {finished_at}")
        print(f"   • Durée     : {duration}s")
        print(f"   • Log file  : {os.path.basename(log_file)}")
        print(f"   • Contexte  : {triggered_by}")

    except (OperationalError, SQLAlchemyError) as db_err:
        db.rollback()
        print(f"❌ Erreur SQLAlchemy : {db_err}")
    except Exception as e:
        db.rollback()
        print(f"💥 Erreur inattendue : {e}")
    finally:
        db.close()

# ============================================================
# 🚀 Entrée CLI
# ============================================================
if __name__ == "__main__":
    if len(sys.argv) < 6:
        print("❌ Utilisation :")
        print("   python3 backend/scripts/log_pipeline.py <run_type> <status> <started_at> <finished_at> <log_file>")
        print("\nExemple :")
        print("   python3 backend/scripts/log_pipeline.py nightly OK 2025-10-07T00:00:00 2025-10-07T00:01:12 backend/logs/pipeline_nightly.log")
        sys.exit(1)

    run_type = sys.argv[1].strip()
    status = sys.argv[2].strip()
    started_at = sys.argv[3].strip()
    finished_at = sys.argv[4].strip()
    log_file = sys.argv[5].strip()

    log_pipeline(run_type, status, started_at, finished_at, log_file)
