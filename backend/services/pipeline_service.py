"""
Service : pipeline_service
Gère la création, le suivi et la finalisation des exécutions de pipeline (ETL, prévision, rafraîchissement, etc.).
Inspiré du comportement d'Inpulse.ai : traçabilité complète + logs par exécution.
"""

import os
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from backend.models.pipeline_run import PipelineRun

# Configuration du logger général
LOGS_DIR = os.path.join("backend", "logs")
os.makedirs(LOGS_DIR, exist_ok=True)
logging.basicConfig(
    filename=os.path.join(LOGS_DIR, "pipeline_service.log"),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)


# ===============================================================
# 1️⃣ — Créer un nouveau run
# ===============================================================
def start_run(db: Session, run_type: str, triggered_by: str | None = None) -> PipelineRun:
    """Démarre une nouvelle exécution du pipeline."""
    try:
        run = PipelineRun(
            run_type=run_type,
            status="RUNNING",
            started_at=datetime.now(),
            triggered_by=triggered_by or "system",
        )
        db.add(run)
        db.commit()
        db.refresh(run)

        log_path = os.path.join(LOGS_DIR, f"run_{run.id}_{run_type}_{datetime.now():%Y%m%d_%H%M%S}.log")
        run.log_file = log_path
        db.commit()

        logging.info(f"🚀 Pipeline run #{run.id} démarré ({run_type}) par {run.triggered_by}")
        return run

    except SQLAlchemyError as e:
        db.rollback()
        logging.error(f"❌ Erreur au démarrage du pipeline : {e}")
        raise


# ===============================================================
# 2️⃣ — Terminer un run
# ===============================================================
def end_run(db: Session, run_id: int, success: bool, message: str | None = None, duration: float | None = None):
    """Marque un run comme terminé avec succès ou échec."""
    try:
        run = db.query(PipelineRun).filter(PipelineRun.id == run_id).first()
        if not run:
            logging.warning(f"⚠️ Run {run_id} introuvable.")
            return None

        run.mark_finished(success=success, duration=duration)
        db.commit()

        status_text = "✅ OK" if success else "❌ FAIL"
        logging.info(f"{status_text} Fin du pipeline run #{run.id} ({run.run_type}) — durée: {duration}s")

        # Append message dans le log
        if run.log_file and message:
            with open(run.log_file, "a") as f:
                f.write(f"\n[{datetime.now()}] {message}\n")

        return run

    except SQLAlchemyError as e:
        db.rollback()
        logging.error(f"💥 Erreur lors de la finalisation du pipeline : {e}")
        raise


# ===============================================================
# 3️⃣ — Ajouter un message de log
# ===============================================================
def log_run(db: Session, run_id: int, message: str, level: str = "INFO"):
    """Ajoute une entrée dans le fichier de log du run."""
    run = db.query(PipelineRun).filter(PipelineRun.id == run_id).first()
    if not run:
        logging.warning(f"Run {run_id} introuvable pour log.")
        return

    line = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] [{level}] {message}\n"

    if run.log_file:
        with open(run.log_file, "a") as f:
            f.write(line)

    getattr(logging, level.lower(), logging.info)(f"📘 Run {run_id}: {message}")


# ===============================================================
# 4️⃣ — Récupération des derniers runs
# ===============================================================
def get_recent_runs(db: Session, limit: int = 10):
    """Retourne les derniers runs pour affichage dashboard."""
    return db.query(PipelineRun).order_by(PipelineRun.started_at.desc()).limit(limit).all()
