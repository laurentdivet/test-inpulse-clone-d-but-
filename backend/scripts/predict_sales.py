#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
🤖 Script : predict_sales.py
--------------------------------------------------------------
Génère les prévisions de ventes à partir du modèle XGBoost
et du dernier dataset exporté par `prepare_dataset.py`.

Étapes :
1️⃣ Chargement du modèle (xgb_model_latest.json ou --model_path)
2️⃣ Chargement du dataset (dernier dataset_sales_*.csv)
3️⃣ Génération d’un horizon futur configurable
4️⃣ Préparation des features
5️⃣ Prédictions XGBoost avec vérification des colonnes
6️⃣ Sauvegarde CSV dans backend/exports/predictions/
7️⃣ Insertion SQL (SalesForecast + ForecastDetail) si activée
8️⃣ Retour d’un dict {"csv_path": ..., "row_count": ...}
==============================================================
"""

import os
import sys
import argparse
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import xgboost as xgb
from dotenv import load_dotenv
from sqlalchemy import insert
from sqlalchemy.exc import SQLAlchemyError

# ============================================================
# 🧩 Bloc d’en-tête standard anti-doublon
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ============================================================
# ⚙️ Chargement du fichier .env
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 📁 Dossiers & configuration
# ============================================================
EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
MODEL_DIR = os.path.join(BACKEND_DIR, "models", "ml")
PRED_DIR = os.path.join(EXPORT_DIR, "predictions")
os.makedirs(PRED_DIR, exist_ok=True)

DEFAULT_HORIZON = int(os.getenv("FORECAST_HORIZON_DAYS", "1"))
FEATURE_COLS = ["price", "weekday", "is_weekend", "month", "day"]

# ============================================================
# 📦 Imports backend
# ============================================================
try:
    from backend.db import SessionLocal
    from backend.models.sales_forecast import SalesForecast
    from backend.models.forecast_details import ForecastDetail
except ModuleNotFoundError as e:
    print(f"❌ Erreur d'import backend : {e}")
    print("💡 Vérifie ton PYTHONPATH ou exécute avec : PYTHONPATH=. python3 backend/scripts/predict_sales.py")
    sys.exit(1)

# ============================================================
# 🔧 Fonctions utilitaires
# ============================================================
def _ensure_columns(df: pd.DataFrame, required: set[str]) -> None:
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes dans le dataset : {missing}")

def _latest_file_from(directory: str, prefix: str) -> str:
    if not os.path.isdir(directory):
        raise FileNotFoundError(f"Dossier introuvable : {directory}")
    files = [f for f in os.listdir(directory) if f.startswith(prefix) and f.endswith(".csv")]
    if not files:
        raise FileNotFoundError(f"Aucun fichier {prefix}*.csv trouvé dans {directory}")
    files.sort()
    return os.path.join(directory, files[-1])

# ============================================================
# 📥 Chargement dataset + modèle
# ============================================================
def load_latest_dataset() -> pd.DataFrame:
    dataset_path = _latest_file_from(EXPORT_DIR, "dataset_sales_")
    print(f"📥 Chargement du dataset : {dataset_path}")
    df = pd.read_csv(dataset_path, parse_dates=["date"])
    if df.empty:
        raise ValueError("❌ Le dataset chargé est vide.")

    # Harmonisation colonnes
    if "quantity" in df.columns and "qty" not in df.columns:
        df.rename(columns={"quantity": "qty"}, inplace=True)
    _ensure_columns(df, {"date", "sku", "qty", "price"})

    cols = ["date", "sku", "qty", "price"]
    if "store_id" in df.columns:
        cols.append("store_id")
    return df[cols].copy()

def load_model(model_path: str | None = None) -> xgb.XGBRegressor:
    """Charge un modèle XGBoost compatible JSON / UBJSON."""
    path = os.path.abspath(model_path) if model_path else os.path.join(MODEL_DIR, "xgb_model_latest.json")
    if not os.path.exists(path):
        raise FileNotFoundError(f"❌ Modèle introuvable : {path}")

    model = xgb.XGBRegressor()

    try:
        # Tentative standard (JSON/UBJ auto)
        model.load_model(path)
        print(f"✅ Modèle chargé depuis : {path}")
    except xgb.core.XGBoostError:
        # Si erreur → tentative binaire (UBJSON)
        print("⚠️  Format UBJSON détecté — relecture binaire en cours...")
        with open(path, "rb") as f:
            model_bytes = f.read()
        booster = xgb.Booster()
        booster.load_model(bytearray(model_bytes))
        model._Booster = booster
        print(f"✅ Modèle binaire chargé depuis : {path}")

    if hasattr(model, "feature_names_in_"):
        print(f"🧩 Features du modèle : {list(model.feature_names_in_)}")

    return model

# ============================================================
# 🗓️ Génération horizon futur
# ============================================================
def generate_future_frame(df_hist: pd.DataFrame, horizon_days: int = 1) -> pd.DataFrame:
    """Crée un DataFrame futur basé sur les ventes passées."""
    if horizon_days <= 0:
        return df_hist.copy()

    last_date = pd.to_datetime(df_hist["date"]).max().date()
    future_dates = [last_date + timedelta(days=i) for i in range(1, horizon_days + 1)]
    key_cols = ["sku"] + (["store_id"] if "store_id" in df_hist.columns else [])

    latest = df_hist.sort_values(["date"] + key_cols).groupby(key_cols, as_index=False).last()

    records = []
    for _, row in latest.iterrows():
        for d in future_dates:
            rec = {"date": d, "sku": row["sku"], "price": float(row["price"])}
            if "store_id" in row:
                rec["store_id"] = row["store_id"]
            records.append(rec)

    return pd.DataFrame(records)

# ============================================================
# 🧮 Préparation des features
# ============================================================
def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["weekday"] = df["date"].dt.weekday
    df["is_weekend"] = (df["weekday"] >= 5).astype(int)
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    for col in FEATURE_COLS:
        if col not in df.columns:
            df[col] = 0.0
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype("float32")

    return df

# ============================================================
# 🤖 Prédiction
# ============================================================
def predict_sales(model: xgb.XGBRegressor, df_features: pd.DataFrame) -> pd.DataFrame:
    """Effectue la prédiction XGBoost."""
    model_features = getattr(model, "feature_names_in_", FEATURE_COLS)
    used_features = [c for c in model_features if c in df_features.columns]

    X_np = df_features[used_features].to_numpy(dtype=np.float32, copy=False)
    y_pred = model.predict(X_np)

    df_pred = df_features.copy()
    df_pred["predicted_sales"] = np.maximum(0, y_pred)
    df_pred["date"] = pd.to_datetime(df_pred["date"]).dt.strftime("%Y-%m-%d")

    cols = ["date", "sku", "predicted_sales", "price"]
    if "store_id" in df_pred.columns:
        cols.insert(2, "store_id")

    return df_pred[cols]

# ============================================================
# 💾 Sauvegarde CSV
# ============================================================
def save_predictions(df: pd.DataFrame) -> str:
    if df.empty:
        raise ValueError("❌ Aucune prédiction à sauvegarder.")
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    csv_path = os.path.join(PRED_DIR, f"predictions_{timestamp}.csv")
    latest_path = os.path.join(PRED_DIR, "predictions_latest.csv")

    df.to_csv(csv_path, index=False, encoding="utf-8")
    df.to_csv(latest_path, index=False, encoding="utf-8")

    print(f"✅ Prédictions sauvegardées → {os.path.abspath(csv_path)}")
    return csv_path

# ============================================================
# 💾 Insertion DB
# ============================================================
def push_predictions_to_db(csv_path: str, horizon_days: int) -> None:
    """Insère les résultats de prédiction dans la base (SalesForecast + ForecastDetail)."""
    if not os.path.exists(csv_path):
        print(f"⚠️ Fichier CSV introuvable : {csv_path}")
        return

    df = pd.read_csv(csv_path)
    if df.empty:
        print("⚠️ Aucun enregistrement à insérer (CSV vide).")
        return

    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["predicted_sales"] = df["predicted_sales"].astype(float)

    db = SessionLocal()
    try:
        forecast = SalesForecast(
            date=datetime.utcnow().date(),
            forecast_horizon=horizon_days,
            predicted_qty=float(df["predicted_sales"].sum()),
            predicted_revenue=None,
            model_version="xgb_v1",
        )
        db.add(forecast)
        db.flush()

        details = [
            {
                "forecast_id": forecast.id,
                "store_id": int(r["store_id"]) if "store_id" in r and not pd.isna(r["store_id"]) else None,
                "menu_item_id": None,
                "forecast_date": r["date"],
                "predicted_qty": float(r["predicted_sales"]),
                "forecast_horizon": horizon_days,
                "model_version": "xgb_v1",
            }
            for _, r in df.iterrows()
        ]

        db.execute(insert(ForecastDetail), details)
        db.commit()
        print(f"✅ {len(details)} prévisions insérées dans ForecastDetail (forecast_id={forecast.id})")

    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur SQLAlchemy : {e}")
        raise
    finally:
        db.close()

# ============================================================
# 🚀 Main
# ============================================================
def main(model_path: str | None = None, horizon_days: int | None = None) -> dict:
    """Point d’entrée principal (CLI & pipeline)."""
    try:
        horizon = int(horizon_days or DEFAULT_HORIZON)
        print(f"\n🕐 Horizon : {horizon} jour(s)")
        model = load_model(model_path)
        df_hist = load_latest_dataset()
        df_future = generate_future_frame(df_hist, horizon_days=horizon)
        df_features = prepare_features(df_future)

        print("🤖 Prédiction XGBoost en cours...")
        df_pred = predict_sales(model, df_features)
        csv_path = save_predictions(df_pred)

        if os.getenv("PREDICT_INSERT_DB", "false").lower() == "true":
            print("💾 Insertion activée → Envoi des prédictions en base MySQL...")
            push_predictions_to_db(csv_path, horizon_days=horizon)

        print(f"🏁 Pipeline de prédiction terminé ({len(df_pred)} lignes).")
        return {"csv_path": csv_path, "row_count": len(df_pred)}

    except Exception as e:
        print(f"💥 Erreur durant la prédiction : {e}")
        raise

# ============================================================
# 🧪 CLI
# ============================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Génère les prévisions de ventes via XGBoost.")
    parser.add_argument("--model_path", type=str, default=None, help="Chemin explicite du modèle .json")
    parser.add_argument("--horizon", type=int, default=None, help="Nombre de jours de prévision (défaut = 1)")
    args = parser.parse_args()

    result = main(model_path=args.model_path, horizon_days=args.horizon)
    print(f"\n📊 Fichier CSV généré : {result['csv_path']} ({result['row_count']} lignes)")
