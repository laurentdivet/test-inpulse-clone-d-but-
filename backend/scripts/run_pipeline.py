"""
Script : run_pipeline.py
Exécution complète du pipeline de prévision (Inpulse.ai clone)
---------------------------------------------------------------
Étapes :
1️⃣ Démarre un nouveau PipelineRun (logging & audit)
2️⃣ Récupère et prépare les données de ventes
3️⃣ Entraîne ou recharge le modèle XGBoost
4️⃣ Génère les prévisions (SalesForecast + ForecastDetail)
5️⃣ Rafraîchit les vues du dashboard
6️⃣ Termine le run et journalise la durée

Usage :
    PYTHONPATH=. python3 backend/scripts/run_pipeline.py --type nightly
"""

import os
import sys
import time
import argparse
from datetime import datetime
from sqlalchemy.orm import Session
from backend.db import SessionLocal
from backend.services import pipeline_service
from backend.scripts import (
    fetch_weather,          # facultatif si météo intégrée
    prepare_dataset,
    train_model,
    predict_sales,
    refresh_views,
)

# ============================================================
# CONFIGURATION
# ============================================================
parser = argparse.ArgumentParser(description="Run the Inpulse pipeline.")
parser.add_argument("--type", type=str, default="manual", help="Type de run: nightly/hourly/manual")
parser.add_argument("--triggered_by", type=str, default="system", help="Utilisateur/process déclencheur")
args = parser.parse_args()

# Démarrage DB
db: Session = SessionLocal()

start_time = time.time()
run = None

try:
    # ============================================================
    # 1️⃣ DÉMARRAGE DU PIPELINE
    # ============================================================
    run = pipeline_service.start_run(db, run_type=args.type, triggered_by=args.triggered_by)
    pipeline_service.log_run(db, run.id, "🚀 Pipeline démarré")

    # ============================================================
    # 2️⃣ PRÉPARATION DU DATASET
    # ============================================================
    pipeline_service.log_run(db, run.id, "📦 Étape 1/4 : Préparation du dataset...")
    dataset_path = prepare_dataset.main()
    pipeline_service.log_run(db, run.id, f"✅ Dataset prêt : {dataset_path}")

    # ============================================================
    # 3️⃣ ENTRAÎNEMENT DU MODÈLE
    # ============================================================
    pipeline_service.log_run(db, run.id, "🤖 Étape 2/4 : Entraînement du modèle XGBoost...")
    model_path = train_model.main()
    pipeline_service.log_run(db, run.id, f"✅ Modèle sauvegardé : {model_path}")

    # ============================================================
    # 4️⃣ PRÉDICTION DES VENTES
    # ============================================================
    pipeline_service.log_run(db, run.id, "📊 Étape 3/4 : Génération des prévisions...")
    predictions_path = predict_sales.main(model_path=model_path)
    pipeline_service.log_run(db, run.id, f"✅ Prévisions générées : {predictions_path}")

    # ============================================================
    # 5️⃣ RAFRAÎCHISSEMENT DES VUES DASHBOARD
    # ============================================================
    pipeline_service.log_run(db, run.id, "📈 Étape 4/4 : Rafraîchissement des vues SQL...")
    refresh_views.main()
    pipeline_service.log_run(db, run.id, "✅ Vues de dashboard actualisées")

    # ============================================================
    # 6️⃣ FINALISATION
    # ============================================================
    duration = round(time.time() - start_time, 2)
    pipeline_service.end_run(db, run.id, success=True, duration=duration, message="Pipeline terminé avec succès")

    print(f"✅ Pipeline terminé avec succès en {duration}s")

except Exception as e:
    if run:
        duration = round(time.time() - start_time, 2)
        pipeline_service.end_run(db, run.id, success=False, duration=duration, message=str(e))
    print(f"❌ Erreur dans le pipeline : {e}")
    sys.exit(1)

finally:
    db.close()
