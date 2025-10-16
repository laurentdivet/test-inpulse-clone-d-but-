#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
====================================================================
🚀 Script : run_pipeline.py (Délice’Go v10.5 Stable ✅)
--------------------------------------------------------------------
Exécute le pipeline complet de prévision :
 1️⃣ Préparation du dataset
 2️⃣ Entraînement du modèle
 3️⃣ Prédiction et insertion des ventes
 4️⃣ Rafraîchissement automatique des dashboards

🧠 Intégration complète :
 - ORM `PipelineRun` (journalisation SQL)
 - Log détaillé (backend/logs/pipeline_runs.log)
 - Gestion d’erreurs et rollback sécurisé
====================================================================
"""

from __future__ import annotations
import os
import sys
import time
import logging
from datetime import datetime
from dotenv import load_dotenv

# ============================================================
# 🧩 Contexte projet
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))            # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))      # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))    # racine projet

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# ============================================================
# ⚙️ Imports backend
# ============================================================
from backend.db import SessionLocal
from backend.models.pipeline_run import PipelineRun
from backend.scripts.prepare_dataset import prepare_dataset
from backend.scripts.train_model import train_model
from backend.scripts.predict_sales import predict_sales
from backend.scripts.refresh_dashboard_views import refresh_dashboard_views

# ============================================================
# ⚙️ Initialisation environnement + logs
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

LOG_DIR = os.path.join(BACKEND_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "pipeline_runs.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("run_pipeline")

# ============================================================
# 🚦 Fonction principale
# ============================================================
def run_pipeline(run_type: str = "manual", debug: bool = False):
    """Exécute le pipeline complet de prévision Délice’Go."""
    start_time = time.time()
    session = SessionLocal()

    # Création d’un enregistrement PipelineRun
    run = PipelineRun(
        run_type=run_type,
        status="RUNNING",
        triggered_by="cron" if run_type != "manual" else "manual",
        log_path=LOG_FILE,
        start_time=datetime.now(),
    )
    session.add(run)
    session.commit()
    logger.info(f"🟢 Nouveau PipelineRun créé (ID={run.id}, type={run_type})")

    try:
        # =====================================================
        # Étape 1️⃣ – Préparation du dataset
        # =====================================================
        logger.info("=" * 70)
        logger.info("📦 Étape 1/4 : Préparation du dataset...")
        dataset_path = prepare_dataset()
        logger.info(f"✅ Dataset généré : {dataset_path}")

        # =====================================================
        # Étape 2️⃣ – Entraînement du modèle
        # =====================================================
        logger.info("=" * 70)
        logger.info("🧠 Étape 2/4 : Entraînement du modèle XGBoost...")
        model_path = train_model(dataset_path)
        logger.info(f"✅ Modèle entraîné et sauvegardé : {model_path}")

        # =====================================================
        # Étape 3️⃣ – Génération et insertion des prévisions
        # =====================================================
        logger.info("=" * 70)
        logger.info("📈 Étape 3/4 : Génération et insertion des prévisions...")
        predictions_path = predict_sales(model_path)
        logger.info(f"✅ Prédictions générées et insérées : {predictions_path}")

        # =====================================================
        # Étape 4️⃣ – Rafraîchissement automatique des dashboards
        # =====================================================
        logger.info("=" * 70)
        logger.info("📊 Étape 4/4 : Rafraîchissement des vues Dashboard...")
        try:
            if refresh_dashboard_views():
                logger.info("✅ Vues Dashboard régénérées avec succès.")
            else:
                logger.warning("⚠️ Rafraîchissement partiel ou incomplet détecté.")
        except Exception as e:
            logger.warning(f"⚠️ Erreur lors du rafraîchissement des dashboards : {e}")

        # =====================================================
        # ✅ Fin du pipeline
        # =====================================================
        duration = round(time.time() - start_time, 2)
        run.status = "SUCCESS"
        run.message = f"Pipeline exécuté avec succès en {duration:.2f}s"
        run.duration_seconds = duration
        run.end_time = datetime.now()

        session.add(run)
        session.commit()
        logger.info("=" * 70)
        logger.info(f"🎉 Pipeline terminé avec succès (Run ID={run.id})")
        logger.info(f"🕒 Durée totale : {duration:.2f} sec")
        logger.info("=" * 70)

    except Exception as e:
        session.rollback()
        duration = round(time.time() - start_time, 2)
        run.status = "FAILED"
        run.message = f"Erreur pipeline : {e}"
        run.duration_seconds = duration
        run.end_time = datetime.now()
        session.add(run)
        session.commit()

        logger.error("❌ Échec du pipeline", exc_info=True)

    finally:
        session.close()
        logger.info("🔚 Session SQLAlchemy fermée.")
        logger.info(f"📘 Log enregistré dans : {LOG_FILE}")

# ============================================================
# 🧠 Point d’entrée CLI
# ============================================================
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Exécution du pipeline Délice’Go")
    parser.add_argument(
        "--type",
        type=str,
        default="manual",
        choices=["manual", "nightly", "hourly"],
        help="Type de run : manual, nightly ou hourly"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Active le mode debug (verbose)",
    )

    args = parser.parse_args()
    logger.info(f"🚀 Lancement du pipeline ({args.type}, debug={args.debug})")
    run_pipeline(args.type, args.debug)
