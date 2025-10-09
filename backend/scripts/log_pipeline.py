#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📜 Script / Service : log_pipeline.py
--------------------------------------------------------------
Journalise et gère les exécutions du pipeline Inpulse-AI Clone
dans la table `pipeline_runs`.

Fournit 4 fonctions principales :
  - start_run(db, run_type, triggered_by)
  - log_run(db, run_id, message)
  - end_run(db, run_id, success, duration, message)
  - attach_logfile(db, run_id, filepath)

💡 Utilisable :
  - directement par `run_pipeline.py`
  - ou en ligne de commande :

    PYTHONPATH=. python3 backend/scripts/log_pipeline.py \
      nightly OK 2025-10-09T00:00:00 2025-10-09T00:01:12 backend/exports/logs/pipeline_nightly.log
==============================================================
"""

import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, OperationalError

# ============================================================
# 🧩 En-tête standard — chemins & .env
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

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
    print("💡 Vérifie ton PYTHONPATH et l’existence du module backend.")
    sys.exit(1)

# ============================================================
# 🧠 FONCTIONS PRINCIPALES — API INTERNE
# ============================================================

def start_run(db: Session, run_type: str, triggered_by: str) -> PipelineRun:
    """Crée un nouveau pipeline_run en base."""
    try:
        run = PipelineRun(
            run_type=run_type.lower(),
            triggered_by=triggered_by,
            status="running",
            started_at=datetime.utcnow(),
            log_messages="",
        )
        db.add(run)
        db.commit()
        db.refresh(run)
        print(f"🆕 Nouveau pipeline_run créé (ID={run.id}, type={run_type})")
        return run
    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur lors de la création du pipeline_run : {e}")
        raise


def log_run(db: Session, run_id: int, message: str) -> None:
    """Ajoute un message dans le champ log_messages."""
    try:
        run = db.get(PipelineRun, run_id)
        if not run:
            print(f"⚠️ PipelineRun {run_id} introuvable pour log.")
            return

        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{timestamp}] {message}"
        print(line)

        existing = (run.log_messages or "").strip()
        run.log_messages = (existing + "\n" + line).strip()
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur lors du log pipeline_run {run_id} : {e}")
        raise


def end_run(
    db: Session,
    run_id: int,
    success: bool,
    duration: float | None = None,
    message: str | None = None,
) -> None:
    """Clôture le run : statut, durée, et message final."""
    try:
        run = db.get(PipelineRun, run_id)
        if not run:
            print(f"⚠️ PipelineRun {run_id} introuvable pour end_run.")
            return

        run.status = "success" if success else "failed"
        run.ended_at = datetime.utcnow()
        if duration:
            run.duration_seconds = duration
        if message:
            timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
            line = f"[{timestamp}] {message}"
            existing = (run.log_messages or "").strip()
            run.log_messages = (existing + "\n" + line).strip()

        db.commit()
        print(f"🏁 PipelineRun {run_id} terminé — statut={run.status}")
    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur de fin de run pour PipelineRun {run_id} : {e}")
        raise


def attach_logfile(db: Session, run_id: int, filepath: str) -> None:
    """Attache un fichier (audit, export, log) au pipeline_run."""
    try:
        run = db.get(PipelineRun, run_id)
        if not run:
            print(f"⚠️ PipelineRun {run_id} introuvable pour attach_logfile.")
            return

        if not os.path.exists(filepath):
            print(f"⚠️ Fichier introuvable : {filepath}")
            return

        relpath = os.path.relpath(filepath, start="backend")
        existing = (run.attachments or "").strip()
        run.attachments = (existing + "\n" + relpath).strip()
        db.commit()
        print(f"📎 Fichier attaché à PipelineRun {run_id} : {relpath}")
    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur lors de l’attachement du fichier : {e}")
        raise

# ============================================================
# 🧾 FONCTION CLI — Rétrocompatibilité
# ============================================================

def log_pipeline(run_type: str, status: str, started_at: str, finished_at: str, log_file: str) -> None:
    """
    Fonction CLI indépendante.
    Insère un enregistrement complet dans pipeline_runs.
    """
    db: Session = SessionLocal()
    try:
        start_dt = datetime.fromisoformat(started_at)
        end_dt = datetime.fromisoformat(finished_at)
        duration = round((end_dt - start_dt).total_seconds(), 2)
        triggered_by = os.getenv("RUN_CONTEXT", "manual").lower()

        normalized_status = status.lower().strip()
        if normalized_status in ("ok", "success"):
            normalized_status = "success"
        elif normalized_status in ("fail", "failed", "error"):
            normalized_status = "failed"
        elif normalized_status == "running":
            normalized_status = "running"
        else:
            normalized_status = "unknown"

        record = PipelineRun(
            run_type=run_type.lower().strip(),
            status=normalized_status,
            started_at=start_dt,
            ended_at=end_dt,
            duration_seconds=duration,
            triggered_by=triggered_by,
            log_messages=f"[{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}] Log pipeline CLI inséré",
        )
        if hasattr(PipelineRun, "attachments"):
            record.attachments = log_file

        db.add(record)
        db.commit()
        db.refresh(record)
        print(f"✅ Log pipeline enregistré (run_id={record.id}, status={record.status})")

    except Exception as e:
        db.rollback()
        print(f"💥 Erreur lors de l’enregistrement CLI : {e}")
    finally:
        db.close()

# ============================================================
# 🚀 Entrée CLI directe
# ============================================================
if __name__ == "__main__":
    if len(sys.argv) == 6:
        run_type, status, started_at, finished_at, log_file = [x.strip() for x in sys.argv[1:6]]
        log_pipeline(run_type, status, started_at, finished_at, log_file)
    else:
        print("💡 Utilisation :")
        print("   python3 backend/scripts/log_pipeline.py <run_type> <status> <started_at> <finished_at> <log_file>")
        print("\nExemple :")
        print("   python3 backend/scripts/log_pipeline.py nightly OK 2025-10-09T00:00:00 2025-10-09T00:01:12 backend/exports/logs/pipeline_nightly.log")
        sys.exit(0)
