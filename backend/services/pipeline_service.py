#!/usr/bin/env python3
"""
============================================================
Service : pipeline_service
------------------------------------------------------------
Gère la création, le suivi et la finalisation des exécutions
de pipeline (ETL, prévision, rafraîchissement, etc.).

🧠 Inspiré du comportement d’Inpulse.ai :
- Traçabilité complète des exécutions
- Logs horodatés par exécution
- Statuts : RUNNING / OK / FAIL
============================================================
"""

import os
import logging
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

# ✅ Import absolu compatible avec backend/
from models.pipeline_run import PipelineRun


# ============================================================
# 🔧 CONFIGURATION DU LOGGING GLOBAL
# ============================================================
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
LOGS_DIR = os.path.join(PROJECT_ROOT, "backend", "logs")
os.makedirs(LOGS_DIR, exist_ok=True)

GLOBAL_LOG_FILE = os.path.join(LOGS_DIR, "pipeline_service.log")

logging.basicConfig(
    filename=GLOBAL_LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    encoding="utf-8",
)

# ============================================================
# 🧱 UTILITAIRES
# ============================================================
def _write_to_file(path: str, message: str):
    """Écrit une ligne dans un fichier, crée le dossier au besoin."""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(message + "\n")
    except Exception as e:
        logging.error(f"⚠️ Erreur d'écriture dans {path} : {e}")


# ============================================================
# 1️⃣ — CRÉER UN NOUVEAU RUN
# ============================================================
def start_run(db: Session, run_type: str = "manual", triggered_by: Optional[str] = None) -> PipelineRun:
    """
    Démarre un nouveau run de pipeline :
    - Crée une entrée PipelineRun en base
    - Génère un fichier de log dédié
    """
    try:
        run = PipelineRun(
            type=run_type,
            status="RUNNING",
            start_time=datetime.utcnow(),
            triggered_by=triggered_by or "system",
        )
        db.add(run)
        db.commit()
        db.refresh(run)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_filename = f"run_{run.id}_{run_type}_{timestamp}.log"
        log_path = os.path.join(LOGS_DIR, log_filename)
        run.log_file = log_path
        db.commit()

        msg = f"🚀 PipelineRun #{run.id} démarré ({run_type}) par {run.triggered_by}"
        print(msg)
        logging.info(msg)
        _write_to_file(log_path, f"[{datetime.now()}] {msg}")

        return run

    except SQLAlchemyError as e:
        db.rollback()
        logging.error(f"❌ Erreur SQL au démarrage du pipeline : {e}")
        raise
    except Exception as e:
        logging.error(f"💥 Erreur inattendue au démarrage du pipeline : {e}")
        raise


# ============================================================
# 2️⃣ — TERMINER UN RUN
# ============================================================
def end_run(
    db: Session,
    run_id: int,
    success: bool,
    message: Optional[str] = None,
    duration: Optional[float] = None,
):
    """
    Termine un run :
    - Met à jour le statut (OK / FAIL)
    - Calcule la durée
    - Journalise la fin du run
    """
    try:
        run = db.query(PipelineRun).filter_by(id=run_id).first()
        if not run:
            logging.warning(f"⚠️ Run {run_id} introuvable à la finalisation.")
            return None

        run.status = "OK" if success else "FAIL"
        run.end_time = datetime.utcnow()
        if duration:
            run.duration_sec = duration
        if message:
            run.message = message

        db.commit()

        status_text = "✅ OK" if success else "❌ FAIL"
        msg = f"{status_text} Fin du pipeline run #{run.id} ({run.type}) — durée: {duration or 'N/A'}s"
        print(msg)
        logging.info(msg)

        if run.log_file:
            _write_to_file(run.log_file, f"[{datetime.now()}] {msg}")
            if message:
                _write_to_file(run.log_file, f"[{datetime.now()}] 📝 {message}")

        return run

    except SQLAlchemyError as e:
        db.rollback()
        logging.error(f"💥 Erreur SQL à la finalisation du pipeline : {e}")
        raise
    except Exception as e:
        logging.error(f"💥 Erreur inattendue à la finalisation du pipeline : {e}")
        raise


# ============================================================
# 3️⃣ — AJOUTER UN MESSAGE DE LOG
# ============================================================
def log_run(db: Session, run_id: int, message: str, level: str = "INFO"):
    """
    Ajoute un message horodaté au fichier de log du run.
    Permet un suivi détaillé étape par étape.
    """
    try:
        run = db.query(PipelineRun).filter_by(id=run_id).first()
        if not run:
            logging.warning(f"⚠️ Run {run_id} introuvable pour log.")
            return

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{timestamp}] [{level}] {message}"

        # Écrit dans le log individuel
        if run.log_file:
            _write_to_file(run.log_file, line)

        # Log global + console
        log_func = getattr(logging, level.lower(), logging.info)
        log_func(f"Run {run_id} | {message}")
        print(f"🧩 Run {run_id} | {message}")

    except Exception as e:
        logging.error(f"⚠️ Erreur lors du log_run(run_id={run_id}) : {e}")


# ============================================================
# 4️⃣ — RÉCUPÉRER LES DERNIERS RUNS
# ============================================================
def get_recent_runs(db: Session, limit: int = 10):
    """
    Retourne les derniers runs du pipeline pour affichage dashboard.
    """
    try:
        return (
            db.query(PipelineRun)
            .order_by(PipelineRun.start_time.desc())
            .limit(limit)
            .all()
        )
    except SQLAlchemyError as e:
        logging.error(f"❌ Erreur SQL lors de get_recent_runs : {e}")
        return []
