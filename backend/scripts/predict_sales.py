#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📈 Script : predict_sales.py (v10.4 Stable ✅)
--------------------------------------------------------------
🎯 Génère les prévisions de ventes à partir du modèle XGBoost.

Étapes :
1️⃣ Chargement du modèle entraîné (xgb_model_latest.json)
2️⃣ Chargement du dataset le plus récent (ou fourni)
3️⃣ Génération des prédictions
4️⃣ Sauvegarde CSV + upsert éventuel en base (agrégés + détails)
==============================================================
"""

from __future__ import annotations

import os
import sys
from typing import Optional, Tuple, Union

from datetime import datetime
import pandas as pd
import xgboost as xgb
from dotenv import load_dotenv

# ============================================================
# ⚙️ Configuration des chemins
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))          # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))    # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))  # racine projet
EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
MODEL_DIR = os.path.join(BACKEND_DIR, "models", "ml")
PREDICT_DIR = os.path.join(BACKEND_DIR, "exports", "predictions")

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# .env (backend prioritaire)
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

os.makedirs(PREDICT_DIR, exist_ok=True)

# Drapeaux d’insertion
PREDICT_INSERT_DB = os.getenv("PREDICT_INSERT_DB", "false").lower() == "true"
INSERT_DETAILS_DEFAULT = True  # insérer forecast_details si on insère en base

# ============================================================
# 🔍 Helpers internes
# ============================================================
def _get_latest_model() -> str:
    """Retourne le modèle le plus récent entraîné."""
    latest_path = os.path.join(MODEL_DIR, "xgb_model_latest.json")
    if not os.path.exists(latest_path):
        raise FileNotFoundError(f"❌ Aucun modèle trouvé dans {MODEL_DIR}")
    return latest_path


def _get_latest_dataset() -> str:
    """Retourne le dataset CSV le plus récent généré par prepare_dataset."""
    files = [
        f for f in os.listdir(EXPORT_DIR)
        if f.startswith("dataset_sales_") and f.endswith(".csv")
    ]
    if not files:
        raise FileNotFoundError(f"❌ Aucun dataset trouvé dans {EXPORT_DIR}")
    latest_file = sorted(files)[-1]
    return os.path.join(EXPORT_DIR, latest_file)


# ============================================================
# 🗄️ Fonctions d’insertions (ORM)
# ============================================================
def _upsert_sales_forecast_row(session, row, pipeline_run_id=None):
    """
    Upsert sur sales_forecasts (clé unique: store_id, menu_item_id, date).
    Met à jour predicted_quantity / predicted_revenue si la ligne existe.
    """
    from backend.models.sales_forecast import SalesForecast

    store_id = int(row.get("store_id", 1))
    menu_item_id = int(row.get("menu_item_id", 1))
    date_val = pd.to_datetime(row["date"]).date()

    sf = (
        session.query(SalesForecast)
        .filter_by(store_id=store_id, menu_item_id=menu_item_id, date=date_val)
        .first()
    )
    if sf:
        sf.predicted_quantity = float(row["predicted_quantity"] or 0.0)
        sf.predicted_revenue = float(row["predicted_revenue"] or 0.0)
        # Confiance si fournie
        if "confidence" in row and row["confidence"] is not None:
            sf.confidence = float(row["confidence"])
    else:
        sf = SalesForecast(
            store_id=store_id,
            menu_item_id=menu_item_id,
            date=date_val,
            predicted_quantity=float(row["predicted_quantity"] or 0.0),
            predicted_revenue=float(row["predicted_revenue"] or 0.0),
            pipeline_run_id=pipeline_run_id,
            confidence=float(row.get("confidence", 0.0) or 0.0),
        )
        session.add(sf)
        session.flush()  # obtenir sf.id
    return sf


def insert_forecast_details(predictions_df: pd.DataFrame, pipeline_run_id: Optional[int] = None) -> int:
    """
    Insère les détails de prévision dans forecast_details (upsert implicite via unique clé v10.4).
    Pour chaque ligne prédite :
      - upsert sur sales_forecasts
      - insert un ForecastDetail lié (si non présent)
    Retourne le nombre de détails insérés.
    """
    from sqlalchemy import and_
    from backend.db import SessionLocal
    from backend.models import ForecastDetail

    session = SessionLocal()
    inserted = 0

    try:
        for _, row in predictions_df.iterrows():
            sf = _upsert_sales_forecast_row(session, row, pipeline_run_id=pipeline_run_id)

            # Vérifier s'il existe déjà un détail pour (sf.id, menu_item_id, store_id, date)
            date_val = pd.to_datetime(row["date"]).date()
            store_id = int(row.get("store_id", 1))
            menu_item_id = int(row.get("menu_item_id", 1))

            exists = (
                session.query(ForecastDetail.id)
                .filter(
                    and_(
                        ForecastDetail.sales_forecast_id == sf.id,
                        ForecastDetail.menu_item_id == menu_item_id,
                        ForecastDetail.store_id == store_id,
                        ForecastDetail.date == date_val,
                    )
                )
                .first()
            )

            if not exists:
                detail = ForecastDetail(
                    sales_forecast_id=sf.id,
                    store_id=store_id,
                    menu_item_id=menu_item_id,
                    date=date_val,
                    hour=int(row["hour"]) if "hour" in row and pd.notna(row["hour"]) else None,
                    predicted_quantity=float(row["predicted_quantity"] or 0.0),
                    predicted_revenue=float(row["predicted_revenue"] or 0.0),
                    temperature=float(row["temperature"]) if "temperature" in row and pd.notna(row["temperature"]) else None,
                    weather_condition=str(row["weather_condition"]) if "weather_condition" in row and pd.notna(row["weather_condition"]) else None,
                    confidence=float(row["confidence"]) if "confidence" in row and pd.notna(row["confidence"]) else 0.0,
                )
                session.add(detail)
                inserted += 1

        session.commit()
        print(f"✅ {inserted} lignes insérées dans forecast_details (avec upsert sales_forecasts).")
        return inserted
    except Exception as e:
        session.rollback()
        print(f"❌ Erreur lors de l’insertion forecast_details : {e}")
        return 0
    finally:
        session.close()


# ============================================================
# 🤖 Prédiction
# ============================================================
def predict_sales(
    model_path: Optional[str] = None,
    dataset_path: Optional[str] = None,
    *,
    return_df: bool = False,
    pipeline_run_id: Optional[int] = None,
    insert_details: Optional[bool] = None,
) -> Union[str, Tuple[str, pd.DataFrame]]:
    """
    Charge le modèle XGBoost et le dataset pour générer les prévisions.

    Paramètres
    ----------
    model_path : str | None
        Chemin du modèle. Si None, utilise xgb_model_latest.json
    dataset_path : str | None
        Chemin du dataset. Si None, utilise le dernier dataset_sales_*.csv
    return_df : bool
        Si True, retourne (chemin_csv, dataframe). Sinon, retourne le chemin CSV.
    pipeline_run_id : int | None
        Identifiant de PipelineRun à associer aux insertions (si activées).
    insert_details : bool | None
        Force l’insertion des détails. Par défaut, suit PREDICT_INSERT_DB.

    Retour
    ------
    str ou (str, DataFrame)
        Chemin absolu du fichier CSV généré, et éventuellement le DataFrame.
    """
    model_path = model_path or _get_latest_model()
    dataset_path = dataset_path or _get_latest_dataset()
    insert_details = PREDICT_INSERT_DB if insert_details is None else insert_details

    print(f"📦 Chargement du modèle : {model_path}")
    model = xgb.XGBRegressor()
    model.load_model(model_path)

    print(f"📊 Chargement du dataset : {dataset_path}")
    df = pd.read_csv(dataset_path)

    # Vérifications features (celles utilisées à l’entraînement)
    required_cols = ["price", "weekday", "is_weekend", "month", "day"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"❌ Colonnes manquantes dans le dataset : {missing}")

    X = df[required_cols]

    print("🤖 Génération des prévisions...")
    preds = model.predict(X)
    # sécurité bornes & arrondis
    df["predicted_quantity"] = pd.Series(preds).clip(lower=0).round(2)
    df["predicted_revenue"] = (df["predicted_quantity"] * df["price"]).round(2)

    # Harmonisation des infos de clé
    if "date" not in df.columns:
        df["date"] = datetime.now().strftime("%Y-%m-%d")
    if "store_id" not in df.columns:
        df["store_id"] = 1
    if "menu_item_id" not in df.columns:
        df["menu_item_id"] = 1

    # Sauvegarde CSV
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    pred_filename = f"predictions_{timestamp}.csv"
    pred_path = os.path.join(PREDICT_DIR, pred_filename)
    latest_path = os.path.join(PREDICT_DIR, "predictions_latest.csv")

    df.to_csv(pred_path, index=False, encoding="utf-8")
    df.to_csv(latest_path, index=False, encoding="utf-8")

    print(f"✅ Prédictions générées → {pred_path}")
    print(f"📎 Alias mis à jour → {latest_path}")
    print(f"🧮 {len(df)} lignes prédites avec succès.")

    # ========================================================
    # 🗄️ Upsert en base (agrégés) + insertion des détails
    # ========================================================
    if PREDICT_INSERT_DB:
        try:
            from backend.db import SessionLocal

            db = SessionLocal()
            print("🗄️ Upsert des prévisions agrégées (sales_forecasts)...")

            upserts = 0
            for _, row in df.iterrows():
                _ = _upsert_sales_forecast_row(db, row, pipeline_run_id=pipeline_run_id)
                upserts += 1
            db.commit()
            db.close()
            print(f"✅ Upserts sales_forecasts : {upserts}")

            if insert_details and INSERT_DETAILS_DEFAULT:
                _ = insert_forecast_details(df, pipeline_run_id=pipeline_run_id)

        except Exception as e:
            print(f"⚠️ Erreur lors de l’insertion SQL : {e}")

    return (os.path.abspath(pred_path), df) if return_df else os.path.abspath(pred_path)


# ============================================================
# 🧪 Mode CLI
# ============================================================
if __name__ == "__main__":
    try:
        output = predict_sales()
        print(f"\n📈 Fichier de prédictions généré : {output if isinstance(output, str) else output[0]}")
    except Exception as e:
        print(f"💥 Erreur dans predict_sales.py : {e}")
