#!/usr/bin/env python3
"""
Script : run_pipeline.py
============================================================
Exécution complète du pipeline de prévision (Inpulse-AI Clone)

Étapes :
1️⃣  Démarre un nouveau PipelineRun (logging & audit)
2️⃣  Récupère et prépare les données de ventes
3️⃣  Entraîne ou recharge le modèle XGBoost
4️⃣  Génère les prévisions (SalesForecast + ForecastDetail)
5️⃣  Rafraîchit les vues SQL du dashboard
6️⃣  Termine le run et journalise la durée d’exécution

Usage :
    PYTHONPATH=. python3 backend/scripts/run_pipeline.py --type nightly --triggered_by cron
Env :
    UPSERT_DB=true|false  → active ou non l’insertion DB par predict_sales (si supportée)
============================================================
"""

import os
import sys
import time
import argparse
import traceback
from sqlalchemy.orm import Session

# === Chargement du backend ===
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from db import SessionLocal
from services import pipeline_service
from scripts import (
    fetch_weather,       # optionnel
    prepare_dataset,
    train_model,
    predict_sales,
    refresh_views,
)

# ============================================================
# ⚙️ CONFIGURATION DU PIPELINE
# ============================================================
parser = argparse.ArgumentParser(description="Run the Inpulse-AI forecasting pipeline.")
parser.add_argument("--type", default="manual", help="Type de run: nightly | hourly | manual")
parser.add_argument("--triggered_by", default="system", help="Utilisateur / processus déclencheur (ex: cron)")
args = parser.parse_args()

UPSERT_DB = os.getenv("UPSERT_DB", "true").lower() == "true"

# ============================================================
# 🧱 INITIALISATION DU CONTEXTE
# ============================================================
db: Session = SessionLocal()
start_time = time.time()
run = None

print("🚀 Lancement du pipeline complet Inpulse-AI Clone")
print(f"🕒 Type de run : {args.type} | Déclenché par : {args.triggered_by}")
print(f"💾 Insertion base de données activée (predict_sales) : {'✅ oui' if UPSERT_DB else '❌ non (dry-run)'}")
print("============================================================\n")

try:
    # ============================================================
    # 1️⃣ DÉMARRAGE DU PIPELINE
    # ============================================================
    run = pipeline_service.start_run(db, run_type=args.type, triggered_by=args.triggered_by)
    pipeline_service.log_run(db, run.id, "🚀 Pipeline démarré avec succès")

    # ============================================================
    # 2️⃣ (OPTIONNEL) RÉCUPÉRATION MÉTÉO
    # ============================================================
    try:
        pipeline_service.log_run(db, run.id, "🌤️ Étape 0 : Récupération des données météo…")
        if hasattr(fetch_weather, "main") and callable(fetch_weather.main):
            fetch_weather.main()
            pipeline_service.log_run(db, run.id, "✅ Données météo mises à jour")
        else:
            pipeline_service.log_run(db, run.id, "⚠️ Étape météo ignorée (module non configuré)")
    except Exception as e:
        pipeline_service.log_run(db, run.id, f"⚠️ Échec récupération météo (non bloquant) : {e}")

    # ============================================================
    # 3️⃣ PRÉPARATION DU DATASET
    # ============================================================
    pipeline_service.log_run(db, run.id, "📦 Étape 1/4 : Préparation du dataset ventes…")
    dataset_path = prepare_dataset.main()
    if not dataset_path or not os.path.exists(dataset_path):
        raise RuntimeError("Échec de la préparation du dataset : aucun fichier généré.")
    pipeline_service.log_run(db, run.id, f"✅ Dataset prêt : {dataset_path}")

    # ============================================================
    # 4️⃣ ENTRAÎNEMENT DU MODÈLE
    # ============================================================
    pipeline_service.log_run(db, run.id, "🤖 Étape 2/4 : Entraînement du modèle XGBoost…")
    model_path = train_model.main()
    if not model_path or not os.path.exists(model_path):
        raise RuntimeError("Échec de l'entraînement : modèle non trouvé.")
    pipeline_service.log_run(db, run.id, f"✅ Modèle sauvegardé : {model_path}")

    # ============================================================
    # 5️⃣ PRÉDICTION DES VENTES
    # ============================================================
    pipeline_service.log_run(db, run.id, "📊 Étape 3/4 : Génération des prévisions…")

    try:
        result = predict_sales.main(model_path=model_path, upsert_db=UPSERT_DB)
    except TypeError:
        result = predict_sales.main(model_path=model_path)

    predictions_path, upsert_summary = None, {}
    if isinstance(result, dict):
        predictions_path = result.get("csv_path")
        upsert_summary = result.get("upsert_summary", {})
    else:
        predictions_path = result

    if not predictions_path or not os.path.exists(predictions_path):
        raise RuntimeError("predict_sales n'a pas retourné de fichier de prédiction valide.")

    pipeline_service.log_run(db, run.id, f"✅ Prévisions enregistrées : {predictions_path}")

    if UPSERT_DB and upsert_summary:
        print("\n🧾 Résumé de l’upsert par predict_sales :")
        print(f"   • 📈 {upsert_summary.get('sales_forecast_inserted', 0)} prévisions insérées")
        print(f"   • 🔁 {upsert_summary.get('sales_forecast_updated', 0)} prévisions mises à jour")
        print(f"   • 🧮 {upsert_summary.get('forecast_detail_count', 0)} lignes ForecastDetail")
        if upsert_summary.get("period_start") and upsert_summary.get("period_end"):
            print(f"   • 📅 Période : {upsert_summary['period_start']} → {upsert_summary['period_end']}")
        print()

    # ============================================================
    # 6️⃣ RAFRAÎCHISSEMENT DES VUES DASHBOARD
    # ============================================================
    pipeline_service.log_run(db, run.id, "📈 Étape 4/4 : Rafraîchissement des vues SQL du dashboard…")
    refresh_views.main()
    pipeline_service.log_run(db, run.id, "✅ Vues SQL actualisées avec succès")

    # ============================================================
    # 7️⃣ FINALISATION DU RUN
    # ============================================================
    duration = round(time.time() - start_time, 2)
    pipeline_service.end_run(db, run.id, success=True, duration=duration, message="Pipeline terminé avec succès")

    print(f"\n✅ Pipeline terminé avec succès en {duration} secondes")
    print("🎯 Tous les modules exécutés sans erreur majeure")

except Exception as e:
    duration = round(time.time() - start_time, 2)
    err_trace = traceback.format_exc()
    if run:
        pipeline_service.end_run(db, run.id, success=False, duration=duration, message=str(e))
    print(f"\n❌ Erreur critique durant le pipeline : {e}")
    print(err_trace)
    sys.exit(1)

finally:
    db.close()
    print("🧹 Session SQLAlchemy fermée proprement.")
