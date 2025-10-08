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
- started_at / ended_at
- duration_seconds
- log_file (chemin complet)
- triggered_by (system | cron | ci | manual)

💡 Utilisation CLI :
    PYTHONPATH=. python3 backend/scripts/log_pipeline.py \
        nightly OK 2025-10-07T00:00:00 2025-10-07T00:01:12 backend/exports/logs/pipeline_nightly.log
==============================================================
"""

import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, OperationalError

# ============================================================
# 🧩 Bloc d’en-tête standard
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ============================================================
# ⚙️ Chargement du fichier .env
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
except ModuleNotFoundError as e:
    print(f"❌ Erreur d'import backend : {e}")
    print("💡 Vérifie ton PYTHONPATH ou l'installation du module backend.")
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
        # --- Conversion ISO8601 ---
        try:
            start_dt = datetime.fromisoformat(started_at)
            end_dt = datetime.fromisoformat(finished_at)
        except ValueError as ve:
            print(f"❌ Format de date invalide : {ve}")
            sys.exit(1)

        duration = round((end_dt - start_dt).total_seconds(), 2)

        # --- Vérifie le fichier log ---
        log_path = os.path.abspath(log_file)
        if not os.path.exists(log_path):
            print(f"⚠️ Fichier de log introuvable : {log_path}")

        # --- Détermine le contexte ---
        env_ctx = os.getenv("RUN_CONTEXT", "").upper()
        if "CI" in env_ctx:
            triggered_by = "ci"
        elif "CRON" in env_ctx:
            triggered_by = "cron"
        elif "SYSTEM" in env_ctx:
            triggered_by = "system"
        else:
            triggered_by = "manual"

        # --- Normalisation du statut ---
        normalized_status = status.upper().strip()
        if normalized_status not in ("OK", "FAIL", "RUNNING"):
            print(f"⚠️ Statut inconnu '{status}', utilisation de 'UNKNOWN'")
            normalized_status = "UNKNOWN"

        # --- Création de l’enregistrement ---
        record = PipelineRun(
            run_type=run_type.lower().strip(),
            status=normalized_status,
            started_at=start_dt,
            ended_at=end_dt,
            duration_seconds=duration,
            triggered_by=triggered_by,
            note=f"Log pipeline {run_type} - {normalized_status}",
            model_path=None,
            dataset_path=None,
            predictions_path=None,
        )

        # Ajoute une trace éventuelle du log_file (si colonne existante)
        if hasattr(PipelineRun, "log_file"):
            setattr(record, "log_file", log_path)

        db.add(record)
        db.commit()

        print("\n✅ Log pipeline enregistré avec succès :")
        print(f"   • Type       : {run_type}")
        print(f"   • Statut     : {normalized_status}")
        print(f"   • Début      : {started_at}")
        print(f"   • Fin        : {finished_at}")
        print(f"   • Durée      : {duration} sec")
        print(f"   • Contexte   : {triggered_by}")
        print(f"   • Log file   : {os.path.basename(log_path)}")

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
        print("   python3 backend/scripts/log_pipeline.py nightly OK 2025-10-07T00:00:00 2025-10-07T00:01:12 backend/exports/logs/pipeline_nightly.log")
        sys.exit(1)

    run_type = sys.argv[1].strip()
    status = sys.argv[2].strip()
    started_at = sys.argv[3].strip()
    finished_at = sys.argv[4].strip()
    log_file = sys.argv[5].strip()

    log_pipeline(run_type, status, started_at, finished_at, log_file)
