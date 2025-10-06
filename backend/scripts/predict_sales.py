#!/usr/bin/env python3
"""
============================================================
Script : run_pipeline.py (production)
------------------------------------------------------------
🎯 Exécution complète du pipeline de prévision (Inpulse-AI Clone)
avec insertion automatique dans SalesForecast + ForecastDetail.

Étapes :
1️⃣ Start PipelineRun (audit)
2️⃣ (Optionnel) Fetch météo
3️⃣ Préparer dataset ventes
4️⃣ Entraîner XGBoost
5️⃣ Prédire (CSV)
6️⃣ Upsert SalesForecast + insert ForecastDetail par ligne prédite
7️⃣ Rafraîchir vues SQL
8️⃣ Finaliser run (durée, statut)

Usage :
    PYTHONPATH=. python3 backend/scripts/run_pipeline.py --type nightly
============================================================
"""

import os
import sys
import time
import argparse
from typing import Tuple, Optional

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy.orm import Session

# ============================================================
# ⚙️ Chargement environnement et chemins robustes
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))              # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))        # backend
ROOT_DIR = os.path.abspath(os.path.join(BACKEND_DIR, ".."))        # racine repo

# Charger .env (backend/ ou racine)
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(ROOT_DIR, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)
else:
    print("⚠️ Aucun fichier .env trouvé. Utilisation des variables système.")

# Ajouter backend au PYTHONPATH pour imports absolus
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# Créer les dossiers nécessaires
EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
MODEL_DIR = os.path.join(BACKEND_DIR, "models", "ml")
PREDICTIONS_DIR = os.path.join(EXPORT_DIR, "predictions")
os.makedirs(EXPORT_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(PREDICTIONS_DIR, exist_ok=True)

# ============================================================
# 🔗 Imports backend
# ============================================================
from db import SessionLocal
from services import pipeline_service
from scripts import (
    fetch_weather,       # facultatif
    prepare_dataset,
    train_model,
    predict_sales,
    refresh_views,
)
from models.menu_item import MenuItem
from models.sales_forecast import SalesForecast
from models.forecast_detail import ForecastDetail


# -------------------------------------------------------------
# 🧰 Fonctions utilitaires
# -------------------------------------------------------------
def load_predictions_csv(csv_path: str) -> pd.DataFrame:
    """Charge et valide le CSV de prédictions produit par predict_sales.py."""
    if not csv_path or not os.path.isfile(csv_path):
        raise FileNotFoundError(f"❌ Fichier de prédictions introuvable : {csv_path}")
    df = pd.read_csv(csv_path)
    # harmoniser colonnes
    if "date" not in df.columns:
        raise ValueError("Le CSV de prédiction doit contenir une colonne 'date'.")
    if "predicted_sales" not in df.columns:
        # tolérance : certains scripts sortent 'yhat' ou 'prediction'
        for alt in ("yhat", "prediction", "forecast"):
            if alt in df.columns:
                df = df.rename(columns={alt: "predicted_sales"})
                break
    required = {"date", "sku", "predicted_sales"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes dans le CSV de prédiction : {missing}")
    if df.empty:
        raise ValueError("Le CSV de prédiction est vide.")
    df["date"] = pd.to_datetime(df["date"]).dt.date
    return df


def upsert_menu_item(session: Session, sku: str, price_hint: Optional[float] = None) -> int:
    """Retourne l'id d'un MenuItem correspondant au sku (création si manquant)."""
    mi = session.query(MenuItem).filter(MenuItem.name == sku).first()
    if mi:
        return mi.id
    mi = MenuItem(name=sku, selling_price=float(price_hint or 0.0))
    session.add(mi)
    session.flush()  # obtient mi.id
    return mi.id


def link_forecast(
    session: Session,
    menu_item_id: int,
    day,
    horizon: int,
    predicted: float,
    model_version: str = "xgb_v1",
) -> SalesForecast:
    """Crée ou met à jour une ligne SalesForecast."""
    sf = (
        session.query(SalesForecast)
        .filter(
            SalesForecast.menu_item_id == menu_item_id,
            SalesForecast.date == day,
            SalesForecast.horizon == horizon,
        )
        .first()
    )
    if sf:
        sf.predicted_sales = float(predicted)
        sf.model_version = model_version
        return sf

    sf = SalesForecast(
        menu_item_id=menu_item_id,
        date=day,
        predicted_sales=float(predicted),
        horizon=horizon,
        model_version=model_version,
    )
    session.add(sf)
    session.flush()
    return sf


def insert_forecast_details_from_csv(
    session: Session,
    csv_path: str,
    horizon_days: int = 7,
    model_version: str = "xgb_v1",
) -> Tuple[int, int]:
    """
    Pour chaque ligne du CSV (date, sku, predicted_sales, price, …),
    crée un ForecastDetail relié au SalesForecast correspondant.
    Retourne (nb_sales_forecasts_upserted, nb_forecast_details_inserted).
    """
    df = load_predictions_csv(csv_path)
    menu_cache: dict[str, int] = {}

    upserts_sf = 0
    inserts_fd = 0

    for _, row in df.iterrows():
        sku = str(row["sku"])
        day = row["date"]
        predicted = float(row["predicted_sales"])
        price_hint = float(row.get("price", 0.0) or 0.0)

        if sku in menu_cache:
            menu_item_id = menu_cache[sku]
        else:
            menu_item_id = upsert_menu_item(session, sku, price_hint=price_hint)
            menu_cache[sku] = menu_item_id

        existed = (
            session.query(SalesForecast)
            .filter(
                SalesForecast.menu_item_id == menu_item_id,
                SalesForecast.date == day,
                SalesForecast.horizon == horizon_days,
            )
            .first()
        )
        sf = link_forecast(
            session,
            menu_item_id,
            day,
            horizon_days,
            predicted,
            model_version=model_version,
        )
        if not existed:
            upserts_sf += 1

        fd = ForecastDetail(
            date=day,
            sales_forecast_id=sf.id,
            menu_item_id=menu_item_id,
            predicted_sales=predicted,
            actual_sales=None,
            forecast_horizon=horizon_days,
            model_version=model_version,
        )
        session.add(fd)
        inserts_fd += 1

    session.commit()
    return upserts_sf, inserts_fd


def _resolve_predictions_path(result) -> str:
    """
    Compat : predict_sales.main() peut renvoyer un str (chemin) ou un dict {"csv_path": "..."}.
    """
    if isinstance(result, str):
        return result
    if isinstance(result, dict):
        return result.get("csv_path")
    return ""


# ============================================================
# 🚀 CLI / main
# ============================================================
parser = argparse.ArgumentParser(description="Run the Inpulse-AI forecasting pipeline.")
parser.add_argument("--type", type=str, default="manual", help="Type de run : nightly | hourly | manual")
parser.add_argument("--triggered_by", type=str, default="system", help="Utilisateur ou processus déclencheur")
parser.add_argument("--horizon", type=int, default=7, help="Horizon de prévision (jours)")
parser.add_argument("--model_version", type=str, default="xgb_v1", help="Version du modèle en BDD")
args = parser.parse_args()

db: Session = SessionLocal()
start_time = time.time()
run = None

print("🚀 Lancement du pipeline complet Inpulse-AI Clone (prod)")
print(f"🕒 Type de run : {args.type} | Déclenché par : {args.triggered_by}")
print(f"🔭 Horizon : {args.horizon} jours | 🧠 Modèle : {args.model_version}\n")

try:
    # 1️⃣ Start pipeline
    run = pipeline_service.start_run(db, run_type=args.type, triggered_by=args.triggered_by)
    pipeline_service.log_run(db, run.id, "🚀 Pipeline démarré")

    # 2️⃣ Étape météo (optionnelle)
    try:
        pipeline_service.log_run(db, run.id, "🌤️ Étape 0 : Récupération des données météo…")
        if callable(getattr(fetch_weather, "main", None)):
            fetch_weather.main()
            pipeline_service.log_run(db, run.id, "✅ Données météo récupérées.")
        else:
            pipeline_service.log_run(db, run.id, "⚠️ Météo ignorée (module non configuré).")
    except Exception as e:
        pipeline_service.log_run(db, run.id, f"⚠️ Échec récupération météo (non bloquant) : {e}")

    # 3️⃣ Dataset
    pipeline_service.log_run(db, run.id, "📦 Étape 1/4 : Génération du dataset ventes…")
    dataset_path = prepare_dataset.main()
    if not dataset_path or not os.path.isfile(dataset_path):
        raise RuntimeError("Échec de la préparation du dataset (fichier manquant).")
    pipeline_service.log_run(db, run.id, f"✅ Dataset prêt : {dataset_path}")

    # 4️⃣ Entraînement du modèle
    pipeline_service.log_run(db, run.id, "🤖 Étape 2/4 : Entraînement du modèle XGBoost…")
    model_path = train_model.main()
    if not model_path or not os.path.isfile(model_path):
        raise RuntimeError("Échec de l'entraînement : modèle non trouvé.")
    pipeline_service.log_run(db, run.id, f"✅ Modèle sauvegardé : {model_path}")

    # 5️⃣ Prédictions
    pipeline_service.log_run(db, run.id, "📊 Étape 3/4 : Génération des prévisions de ventes…")
    result = None
    try:
        # compat nouvelle signature
        result = predict_sales.main(model_path=model_path)
    except TypeError:
        # si ancienne signature, sans param
        result = predict_sales.main()

    predictions_path = _resolve_predictions_path(result)
    if not predictions_path or not os.path.isfile(predictions_path):
        raise RuntimeError("predict_sales n'a pas retourné de fichier de prédiction valide.")
    pipeline_service.log_run(db, run.id, f"✅ Fichier de prévisions généré : {predictions_path}")

    # 6️⃣ Insertion DB : SalesForecast + ForecastDetail
    pipeline_service.log_run(db, run.id, "🧩 Étape 3bis : Insertion en base des prévisions…")
    upserts_sf, inserts_fd = insert_forecast_details_from_csv(
        db, predictions_path, horizon_days=args.horizon, model_version=args.model_version
    )
    pipeline_service.log_run(
        db, run.id,
        f"✅ Insertion terminée : SalesForecast={upserts_sf}, ForecastDetail={inserts_fd}"
    )

    # 7️⃣ Rafraîchissement des vues SQL
    pipeline_service.log_run(db, run.id, "📈 Étape 4/4 : Rafraîchissement des vues SQL…")
    # Assure compat : nos scripts exposent `main()`
    if callable(getattr(refresh_views, "main", None)):
        refresh_views.main()
    else:
        # fallback si quelqu'un a nommé la fonction différemment
        if callable(getattr(refresh_views, "refresh_views", None)):
            refresh_views.refresh_views()
        else:
            raise RuntimeError("refresh_views ne fournit ni main() ni refresh_views().")
    pipeline_service.log_run(db, run.id, "✅ Vues SQL actualisées avec succès.")

    # 8️⃣ Fin du pipeline
    duration = round(time.time() - start_time, 2)
    pipeline_service.end_run(db, run.id, success=True, duration=duration, message="Pipeline terminé avec succès ✅")
    print(f"\n✅ Pipeline terminé en {duration:.2f}s.")

except Exception as e:
    duration = round(time.time() - start_time, 2)
    if run:
        pipeline_service.end_run(db, run.id, success=False, duration=duration, message=str(e))
    print(f"\n💥 Erreur critique durant le pipeline : {e}")
    sys.exit(1)

finally:
    db.close()
    print("🧹 Session SQLAlchemy fermée proprement.\n")
