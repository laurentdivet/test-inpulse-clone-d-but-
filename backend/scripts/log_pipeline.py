#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📜 Script / Service : log_pipeline.py (version stable finale)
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
      nightly OK 2025-10-09T00:00:00 2025-10-09T00:01:12 backend/logs/pipeline_nightly.log
==============================================================
"""

import os
import sys
from datetime import datetime, timezone
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

# ============================================================
# 🧩 Initialisation & environnement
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
except Exception as e:
    print(f"❌ Erreur d’import backend : {e}")
    sys.exit(1)

# ============================================================
# 🧠 Fonctions principales
# ============================================================

def start_run(db: Session, run_type: str, triggered_by: str) -> PipelineRun:
    """Crée un nouveau PipelineRun avec statut 'running'."""
    try:
        run = PipelineRun(
            run_type=run_type.upper(),
            triggered_by=triggered_by,
            status="RUNNING",
            start_time=datetime.now(timezone.utc),
            log_messages="",
        )
        db.add(run)
        db.commit()
        db.refresh(run)
        print(f"� Nouveau PipelineRun créé (ID={run.id}, type={run_type})")
        return run
    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur lors de la création du PipelineRun : {e}")
        raise


def log_run(db: Session, run_id: int, message: str) -> None:
    """Ajoute une ligne de log dans log_messages."""
    try:
        run = db.get(PipelineRun, run_id)
        if not run:
            print(f"⚠️ PipelineRun {run_id} introuvable pour log.")
            return
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{ts}] {message}"
        existing = (getattr(run, 'log_messages', None) or "").strip()
        setattr(run, 'log_messages', (existing + "\n" + line).strip())
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur lors du log du PipelineRun {run_id} : {e}")


def end_run(
    db: Session,
    run_id: int,
    success: bool,
    duration: float | None = None,
    message: str | None = None,
) -> None:
    """Marque la fin du run et met à jour son statut."""
    try:
        run = db.get(PipelineRun, run_id)
        if not run:
            print(f"⚠️ PipelineRun {run_id} introuvable pour end_run.")
            return
        run.status = "SUCCESS" if success else "FAILED"
        setattr(run, 'end_time', datetime.now(timezone.utc))
        if duration is not None:
            run.duration_seconds = duration
        if message:
            ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            existing = (getattr(run, 'log_messages', None) or "")
            setattr(run, 'log_messages', existing + f"\n[{ts}] {message}")
        db.commit()
        print(f"🏁 PipelineRun {run_id} terminé — statut={run.status}")
    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur lors de la clôture du run : {e}")


def attach_logfile(db: Session, run_id: int, filepath: str) -> None:
    """Attache un fichier (audit, log, export) au PipelineRun."""
    try:
        run = db.get(PipelineRun, run_id)
        if not run:
            print(f"⚠️ PipelineRun {run_id} introuvable pour attach_logfile.")
            return
        if not os.path.exists(filepath):
            print(f"⚠️ Fichier introuvable : {filepath}")
            return
        rel = os.path.relpath(filepath, start="backend")
        run.attachments = ((run.attachments or "") + "\n" + rel).strip()
        db.commit()
        print(f"📎 Fichier attaché à PipelineRun {run_id} : {rel}")
    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur d’attachement : {e}")


# ============================================================
# 🧾 Fonction CLI — appelée par run_incremental.sh
# ============================================================

def log_pipeline(run_type: str, status: str, started_at: str, finished_at: str, log_file: str) -> None:
    """Insère un enregistrement complet dans pipeline_runs."""
    db = SessionLocal()
    try:
        start_dt = datetime.fromisoformat(started_at)
        end_dt = datetime.fromisoformat(finished_at)
        duration = round((end_dt - start_dt).total_seconds(), 2)
        triggered_by = os.getenv("RUN_CONTEXT", "manual").lower()

        normalized_status = status.strip().upper()
        if normalized_status in ("OK", "SUCCESS"):
            normalized_status = "SUCCESS"
        elif normalized_status in ("FAIL", "FAILED", "ERROR"):
            normalized_status = "FAILED"
        elif normalized_status == "RUNNING":
            normalized_status = "RUNNING"
        else:
            normalized_status = "UNKNOWN"

        record = PipelineRun(
            run_type=run_type.upper().strip(),
            status=normalized_status,
            triggered_by=triggered_by,
            start_time=start_dt,
            end_time=end_dt,
            duration_seconds=duration,
            log_path=os.path.abspath(log_file),
            log_messages=f"[{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}] Log pipeline CLI inséré.",
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        print(f"✅ Nouveau run enregistré (ID={record.id}, status={record.status})")

    except Exception as e:
        db.rollback()
        print(f"💥 Erreur lors de l’insertion du run : {e}")
        raise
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
        print("💡 Usage :")
        print("   python3 backend/scripts/log_pipeline.py <run_type> <status> <started_at> <finished_at> <log_file>")
        sys.exit(0)
