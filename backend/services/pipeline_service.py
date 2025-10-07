#!/usr/bin/env python3
# -*- coding: utf-8 -*-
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
- Rattachement automatique de fichiers d’audit
- Nettoyage des anciens runs / logs
============================================================
"""

import os
import logging
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

# ✅ Import stable
from backend.models.pipeline_run import PipelineRun


# ============================================================
# 🔧 CONFIGURATION LOGGING GLOBAL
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
    """Écrit une ligne dans un fichier de log, crée le dossier si nécessaire."""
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
    """Crée une nouvelle entrée PipelineRun et initialise son log."""
    try:
        run = PipelineRun(
            run_type=run_type,
            status="RUNNING",
            started_at=datetime.utcnow(),
            triggered_by=triggered_by or "system",
        )
        db.add(run)
        db.commit()
        db.refresh(run)

        # Log dédié
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_filename = f"run_{run.id}_{run_type}_{timestamp}.log"
        log_path = os.path.join(LOGS_DIR, log_filename)
        run.log_file = log_path
        db.commit()

        msg = f"🚀 Run #{run.id} démarré ({run.run_type}) par {run.triggered_by}"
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
    """Met fin à un PipelineRun et journalise l’état final."""
    try:
        run = db.query(PipelineRun).filter_by(id=run_id).first()
        if not run:
            logging.warning(f"⚠️ Run {run_id} introuvable à la finalisation.")
            return None

        run.status = "OK" if success else "FAIL"
        run.ended_at = datetime.utcnow()
        if duration:
            run.duration_sec = duration
        if message:
            run.message = message

        db.commit()

        status_text = "✅ OK" if success else "❌ FAIL"
        msg = f"{status_text} Fin du pipeline run #{run.id} ({run.run_type}) — durée: {duration or 'N/A'}s"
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
# 3️⃣ — AJOUTER UN LOG D'ÉTAPE
# ============================================================
def log_run(db: Session, run_id: int, message: str, level: str = "INFO"):
    """Ajoute un message horodaté dans le log du run + fichier global."""
    try:
        run = db.query(PipelineRun).filter_by(id=run_id).first()
        if not run:
            logging.warning(f"⚠️ Run {run_id} introuvable pour log.")
            return

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{timestamp}] [{level}] {message}"

        if run.log_file:
            _write_to_file(run.log_file, line)

        log_func = getattr(logging, level.lower(), logging.info)
        log_func(f"Run {run_id} | {message}")
        print(f"🧩 Run {run_id} | {message}")

    except Exception as e:
        logging.error(f"⚠️ Erreur lors du log_run(run_id={run_id}) : {e}")


# ============================================================
# 4️⃣ — ATTACHER UN FICHIER D’AUDIT AU RUN
# ============================================================
def attach_logfile(db: Session, run_id: int, filepath: str):
    """
    Attache un fichier (audit, rapport, export) à un run existant.
    Le champ `log_file` du modèle est mis à jour si disponible.
    """
    try:
        run = db.query(PipelineRun).filter_by(id=run_id).first()
        if not run:
            logging.warning(f"⚠️ Impossible d’attacher {filepath} : run {run_id} introuvable.")
            return

        abs_path = os.path.abspath(filepath)
        if not os.path.exists(abs_path):
            logging.warning(f"⚠️ Fichier inexistant : {abs_path}")
            return

        # Si le modèle a un champ log_file → maj directe
        if hasattr(run, "log_file") and not run.log_file:
            run.log_file = abs_path
        else:
            # sinon journaliser dans logs
            _write_to_file(GLOBAL_LOG_FILE, f"[{datetime.now()}] 🧾 Fichier attaché au run {run_id} : {abs_path}")

        db.commit()
        msg = f"📎 Fichier attaché au run #{run_id} → {abs_path}"
        print(msg)
        logging.info(msg)

    except Exception as e:
        logging.error(f"💥 Erreur attach_logfile(run_id={run_id}) : {e}")


# ============================================================
# 5️⃣ — RÉCUPÉRER LES DERNIERS RUNS
# ============================================================
def get_recent_runs(db: Session, limit: int = 10):
    """Retourne les derniers PipelineRuns pour affichage dashboard."""
    try:
        return (
            db.query(PipelineRun)
            .order_by(PipelineRun.started_at.desc())
            .limit(limit)
            .all()
        )
    except SQLAlchemyError as e:
        logging.error(f"❌ Erreur SQL lors de get_recent_runs : {e}")
        return []


# ============================================================
# 6️⃣ — NETTOYAGE AUTOMATIQUE (LOG ROTATION)
# ============================================================
def cleanup_old_runs(db: Session, days: int = 30):
    """
    Supprime les anciens runs (et leurs logs) plus vieux que X jours.
    Utilisé dans les tâches de maintenance nocturnes.
    """
    try:
        cutoff = datetime.utcnow() - timedelta(days=days)
        old_runs = db.query(PipelineRun).filter(PipelineRun.started_at < cutoff).all()

        count = 0
        for run in old_runs:
            # suppression fichier log
            if run.log_file and os.path.exists(run.log_file):
                try:
                    os.remove(run.log_file)
                except Exception as e:
                    logging.warning(f"⚠️ Impossible de supprimer {run.log_file} : {e}")

            db.delete(run)
            count += 1

        db.commit()
        logging.info(f"🧹 {count} anciens runs supprimés (> {days} jours).")
        print(f"🧹 {count} anciens runs supprimés (> {days} jours).")

    except SQLAlchemyError as e:
        db.rollback()
        logging.error(f"💥 Erreur SQL pendant cleanup_old_runs : {e}")
    except Exception as e:
        logging.error(f"💥 Erreur inattendue pendant cleanup_old_runs : {e}")
