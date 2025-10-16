#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
====================================================================
🚀 Script : run_pipeline.py (Délice’Go v10.4 Stable ✅)
--------------------------------------------------------------------
Exécute le pipeline complet de prévision :
 1️⃣ Préparation du dataset
 2️⃣ Entraînement du modèle
 3️⃣ Prédiction des ventes
 4️⃣ Insertion et rafraîchissement des dashboards

🧠 Intégration complète :
 - ORM `PipelineRun` (journalisation SQL)
 - Log détaillé (backend/logs/pipeline_runs.log)
 - Gestion des erreurs + rollback transaction
====================================================================
"""

import os
import sys
import time
import logging
from datetime import datetime
from dotenv import load_dotenv

# ============================================================
# 🧩 Préparation du contexte projet
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))
for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# ============================================================
# ⚙️ Imports backend
# ============================================================
from backend.db import SessionLocal
from backend.models import PipelineRun
from backend.scripts.prepare_dataset import prepare_dataset
from backend.scripts.train_model import train_model
from backend.scripts.predict_sales import predict_sales
from backend.scripts.refresh_dashboard_views import refresh_views  # ✅ Nom corrigé

# ============================================================
# ⚙️ Initialisation environnement et logging
# ============================================================
load_dotenv()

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
)
logger = logging.getLogger(__name__)

# ============================================================
# 🚦 Fonction principale du pipeline
# ============================================================
def run_pipeline(run_type: str = "manual", debug: bool = False):
    """Exécute le pipeline complet de prévision Délice’Go."""
    start_time = time.time()
    session = SessionLocal()

    # 🔹 Créer un enregistrement PipelineRun
    run = PipelineRun(
        run_type=run_type,
        status="RUNNING",
        triggered_by="cron" if run_type != "manual" else "manual",
        log_path=LOG_FILE,
    )
    session.add(run)
    session.commit()
    logger.info(f"🟢 Nouveau PipelineRun créé (ID={run.id}, type={run_type})")

    try:
        # =====================================================
        # Étape 1️⃣ – Préparation du dataset
        # =====================================================
        dataset_path = prepare_dataset()
        logger.info(f"✅ Dataset prêt : {dataset_path}")

        # =====================================================
        # Étape 2️⃣ – Entraînement du modèle
        # =====================================================
        model_path = train_model(dataset_path)
        logger.info(f"✅ Modèle entraîné : {model_path}")

        # =====================================================
        # Étape 3️⃣ – Prédiction des ventes
        # =====================================================
        predictions_path = predict_sales(model_path)
        logger.info(f"✅ Prédictions générées : {predictions_path}")

        # =====================================================
        # Étape 4️⃣ – Rafraîchissement des vues Dashboard
        # =====================================================
        try:
            logger.info("\n==============================================================")
            logger.info("🚀 Rafraîchissement des vues Dashboard Inpulse-AI Clone")
            logger.info("--------------------------------------------------------------")

            success = refresh_views()
            if success:
                logger.info("✅ Dashboards rafraîchis avec succès.")
            else:
                logger.warning("⚠️ Rafraîchissement partiel ou incomplet détecté.")
        except Exception as e:
            logger.warning(f"⚠️ Erreur lors du rafraîchissement des vues : {e}")

        # =====================================================
        # ✅ Fin du pipeline – Mise à jour du statut
        # =====================================================
        run.status = "SUCCESS"
        run.message = "Pipeline exécuté avec succès."
        run.duration_seconds = round(time.time() - start_time, 2)
        run.end_time = datetime.now()
        session.add(run)
        session.commit()

        logger.info(f"🎉 Pipeline terminé avec succès (Run ID={run.id})")

    except Exception as e:
        session.rollback()
        run.status = "FAILED"
        run.message = f"Erreur pipeline : {e}"
        run.duration_seconds = round(time.time() - start_time, 2)
        run.end_time = datetime.now()
        session.add(run)
        session.commit()
        logger.error(f"❌ Échec du pipeline : {e}", exc_info=True)

    finally:
        session.close()
        logger.info("🔚 Session SQLAlchemy fermée.")

# ============================================================
# 🧠 Point d’entrée CLI
# ============================================================
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Exécution du pipeline Délice’Go")
    parser.add_argument(
        "--type", type=str, default="manual",
        help="Type de run : nightly, manual, incremental..."
    )
    parser.add_argument(
        "--debug", action="store_true", help="Mode debug (log détaillé)"
    )
    args = parser.parse_args()

    logger.info(f"🚀 Lancement du pipeline ({args.type}, debug={args.debug}) ...")
    run_pipeline(args.type, args.debug)
