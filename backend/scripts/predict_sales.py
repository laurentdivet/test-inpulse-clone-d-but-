#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
🤖 Script : predict_sales.py (VERSION FINALE ABSOLUE)
--------------------------------------------------------------
Pipeline stable avec :
✅ Chemins absolus
✅ Gestion des colonnes manquantes
✅ Vérification dataset complet
✅ Insertion SQL idempotente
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
from sqlalchemy import insert, text
from sqlalchemy.exc import SQLAlchemyError

# === 📁 Chemins absolus ===
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))
EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
MODEL_DIR = os.path.join(BACKEND_DIR, "models", "ml")
PRED_DIR = os.path.join(EXPORT_DIR, "predictions")

os.makedirs(PRED_DIR, exist_ok=True)

# === Variables d'environnement ===
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
load_dotenv(dotenv_backend if os.path.exists(dotenv_backend) else dotenv_root)

DEFAULT_HORIZON = int(os.getenv("FORECAST_HORIZON_DAYS", "3"))
FEATURE_COLS = ["price", "weekday", "is_weekend", "month", "day"]

# === Imports backend ===
sys.path.insert(0, PROJECT_ROOT)
from backend.db import SessionLocal
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_details import ForecastDetail


# ============================================================
# 📦 Chargement du modèle
# ============================================================
def load_model() -> xgb.XGBRegressor:
    model_path = os.path.join(MODEL_DIR, "xgb_model_latest.json")
    model_path = os.path.abspath(model_path)
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"❌ Modèle introuvable : {model_path}")
    print(f"✅ Modèle chargé depuis : {model_path}")
    model = xgb.XGBRegressor()
    model.load_model(model_path)
    return model


# ============================================================
# 📊 Chargement du dataset (chemin absolu obligatoire)
# ============================================================
def load_dataset() -> pd.DataFrame:
    """Charge le dataset le plus récent depuis backend/exports."""
    dataset_path = os.path.join(EXPORT_DIR, "dataset_sales_latest.csv")
    dataset_path = os.path.abspath(dataset_path)

    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"❌ Fichier introuvable : {dataset_path}")

    df = pd.read_csv(dataset_path)
    if df.empty:
        raise ValueError(f"❌ Dataset vide : {dataset_path}")

    df.columns = [c.lower().strip() for c in df.columns]

    # Correction des noms de colonnes
    rename_map = {
        "sales_date": "date",
        "sale_date": "date",
        "menu_item_name": "sku",
        "quantity": "qty",
        "total_revenue": "price",
    }
    for old, new in rename_map.items():
        if old in df.columns and new not in df.columns:
            df.rename(columns={old: new}, inplace=True)

    # Colonnes obligatoires
    for col in ["date", "sku", "price"]:
        if col not in df.columns:
            print(f"⚠️ Colonne manquante détectée : {col} → ajout par défaut.")
            if col == "date":
                df[col] = pd.Timestamp.today().normalize()
            elif col == "sku":
                df[col] = "unknown"
            elif col == "price":
                df[col] = 0.0

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0)
    print(f"📊 Dataset chargé ({len(df)} lignes) depuis : {dataset_path}")
    return df


# ============================================================
# 🧮 Préparation et prédiction
# ============================================================
def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    # ✅ Conversion de la colonne date en datetime si besoin
    if not pd.api.types.is_datetime64_any_dtype(df["date"]):
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    df["weekday"] = df["date"].dt.weekday
    df["is_weekend"] = (df["weekday"] >= 5).astype(int)
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day
    return df


def generate_future(df: pd.DataFrame, horizon: int) -> pd.DataFrame:
    last_date = pd.to_datetime(df["date"]).max().date()
    future_dates = [last_date + timedelta(days=i) for i in range(1, horizon + 1)]
    latest = df.groupby("sku", as_index=False).last()

    rows = []
    for _, row in latest.iterrows():
        for d in future_dates:
            rows.append({
                "date": d,
                "sku": row["sku"],
                "price": row["price"],
            })
    return pd.DataFrame(rows)


def predict_sales(model, df: pd.DataFrame) -> pd.DataFrame:
    X = df[FEATURE_COLS]
    preds = np.maximum(0, model.predict(X))
    df["predicted_sales"] = preds
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    return df


# ============================================================
# 💾 Sauvegarde et insertion
# ============================================================
def save_predictions(df: pd.DataFrame) -> str:
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    path = os.path.join(PRED_DIR, f"predictions_{ts}.csv")
    alias = os.path.join(PRED_DIR, "predictions_latest.csv")
    df.to_csv(path, index=False)
    df.to_csv(alias, index=False)
    print(f"✅ Prédictions sauvegardées dans : {path}")
    return path


def push_to_db(csv_path: str, horizon: int):
    df = pd.read_csv(csv_path)
    if df.empty:
        print("⚠️ Rien à insérer en base.")
        return

    db = SessionLocal()
    try:
        # Supprimer doublons du jour
        db.execute(
            text("DELETE FROM sales_forecasts WHERE date = CURDATE() AND store_id=1 AND menu_item_id=1")
        )
        db.commit()

        forecast = SalesForecast(
            date=datetime.utcnow().date(),
            forecast_horizon=horizon,
            predicted_qty=df["predicted_sales"].sum(),
            model_version="xgb_v1",
            store_id=1,
            menu_item_id=1,
        )
        db.add(forecast)
        db.flush()

        details = [
            {
                "forecast_id": forecast.id,
                "forecast_date": r["date"],
                "predicted_qty": r["predicted_sales"],
                "forecast_horizon": horizon,
                "model_version": "xgb_v1",
                "store_id": 1,
                "menu_item_id": 1,
            }
            for _, r in df.iterrows()
        ]

        db.execute(insert(ForecastDetail), details)
        db.commit()
        print(f"💾 {len(details)} lignes insérées dans ForecastDetail.")
    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur SQL : {e}")
    finally:
        db.close()


# ============================================================
# 🚀 Main
# ============================================================
def main(horizon=None):
    horizon = int(horizon or DEFAULT_HORIZON)
    model = load_model()
    df_hist = load_dataset()
    df_future = generate_future(df_hist, horizon)
    df_feat = prepare_features(df_future)
    df_pred = predict_sales(model, df_feat)
    csv_path = save_predictions(df_pred)
    push_to_db(csv_path, horizon)
    print(f"🏁 Prédictions terminées avec succès ({len(df_pred)} lignes).")
    return df_pred.to_dict(orient="records")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--horizon", type=int, default=None)
    args = parser.parse_args()
    main(args.horizon)
