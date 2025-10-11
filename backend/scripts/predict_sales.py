#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
🤖 Script : predict_sales.py (VERSION FINALE)
--------------------------------------------------------------
Pipeline stable avec :
✅ Chemins absolus
✅ Gestion des colonnes manquantes
✅ Vérification dataset complet
✅ Insertion SQL idempotente (optionnelle)
✅ Interface compatible run_pipeline.py (insert_db + retour str)
==============================================================
"""

from __future__ import annotations

import os
import sys
import argparse
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

import numpy as np
import pandas as pd
import xgboost as xgb
from dotenv import load_dotenv
from sqlalchemy import insert, text
from sqlalchemy.exc import SQLAlchemyError

# === 📁 Chemins absolus ===
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))           # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))     # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))   # repo root
EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
MODEL_DIR = os.path.join(BACKEND_DIR, "models", "ml")
PRED_DIR = os.path.join(EXPORT_DIR, "predictions")

os.makedirs(EXPORT_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(PRED_DIR, exist_ok=True)

# === Variables d'environnement ===
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
load_dotenv(dotenv_backend if os.path.exists(dotenv_backend) else dotenv_root)

DEFAULT_HORIZON = int(os.getenv("FORECAST_HORIZON_DAYS", "3"))
ENV_PREDICT_INSERT_DB = os.getenv("PREDICT_INSERT_DB", "false").lower() == "true"

FEATURE_COLS = ["price", "weekday", "is_weekend", "month", "day"]

# === Imports backend ===
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

try:
    from backend.db import SessionLocal
    from backend.models.sales_forecast import SalesForecast
    from backend.models.forecast_details import ForecastDetail
except Exception as e:
    # Permet de lancer le script sans DB pour génération CSV
    SessionLocal = None  # type: ignore
    SalesForecast = None  # type: ignore
    ForecastDetail = None  # type: ignore
    print(f"ℹ️ DB non disponible ou imports backend indisponibles ({e}) — mode CSV seul.")


# ============================================================
# 📦 Chargement du modèle
# ============================================================
def load_model(model_path: Optional[str] = None) -> xgb.XGBRegressor:
    """
    Charge un modèle XGBoost depuis un .json (format Booster/XGBRegressor).
    Si model_path est None, prend xgb_model_latest.json.
    """
    path = model_path or os.path.join(MODEL_DIR, "xgb_model_latest.json")
    path = os.path.abspath(path)
    if not os.path.exists(path):
        raise FileNotFoundError(f"❌ Modèle introuvable : {path}")

    model = xgb.XGBRegressor()
    model.load_model(path)
    print(f"✅ Modèle chargé depuis : {path}")
    return model


# ============================================================
# 📊 Chargement du dataset le plus récent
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

    # Harmonisation des noms si besoin
    rename_map = {
        "sales_date": "date",
        "sale_date": "date",
        "menu_item_name": "sku",
        "quantity": "qty",
        "total_revenue": "price",  # si jamais on avait du revenue
        "total_qty": "qty",
    }
    for old, new in rename_map.items():
        if old in df.columns and new not in df.columns:
            df.rename(columns={old: new}, inplace=True)

    # Colonnes minimales pour construire les features
    if "date" not in df.columns:
        df["date"] = pd.Timestamp.today().normalize()
        print("⚠️ Colonne manquante 'date' → valeur par défaut (aujourd'hui).")
    if "sku" not in df.columns:
        df["sku"] = "ALL"
        print("⚠️ Colonne manquante 'sku' → valeur par défaut 'ALL'.")
    if "price" not in df.columns:
        df["price"] = 0.0
        print("⚠️ Colonne manquante 'price' → 0.0.")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"]).copy()
    df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0.0)

    print(f"📊 Dataset chargé ({len(df)} lignes) depuis : {dataset_path}")
    return df


# ============================================================
# 🧮 Préparation et prédiction
# ============================================================
def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les features temporelles nécessaires à la prédiction."""
    if not pd.api.types.is_datetime64_any_dtype(df["date"]):
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"]).copy()

    df["weekday"] = df["date"].dt.weekday
    df["is_weekend"] = (df["weekday"] >= 5).astype(int)
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day
    # Garantir toutes les colonnes features présentes
    for c in FEATURE_COLS:
        if c not in df.columns:
            df[c] = 0
    return df


def generate_future(df_hist: pd.DataFrame, horizon: int) -> pd.DataFrame:
    """
    Génère un grid {sku × dates futures} en recopiant le dernier prix connu.
    """
    last_date = pd.to_datetime(df_hist["date"]).max().date()
    future_dates = [last_date + timedelta(days=i) for i in range(1, horizon + 1)]
    latest_price = (
        df_hist.sort_values("date")
        .groupby("sku", as_index=False)
        .last()[["sku", "price"]]
    )

    rows = []
    for _, row in latest_price.iterrows():
        for d in future_dates:
            rows.append({"date": d, "sku": row["sku"], "price": row["price"]})
    fut = pd.DataFrame(rows)
    return fut


def predict_with_model(model: xgb.XGBRegressor, df_feat: pd.DataFrame) -> pd.DataFrame:
    X = df_feat[FEATURE_COLS]
    preds = np.maximum(0, model.predict(X))  # clamp >= 0
    out = df_feat.copy()
    out["predicted_sales"] = preds.astype(float)
    out["date"] = pd.to_datetime(out["date"]).dt.strftime("%Y-%m-%d")
    return out[["date", "sku", "price", "predicted_sales"]]


# ============================================================
# 💾 Sauvegarde et insertion
# ============================================================
def save_predictions(df: pd.DataFrame) -> str:
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    path = os.path.abspath(os.path.join(PRED_DIR, f"predictions_{ts}.csv"))
    alias = os.path.abspath(os.path.join(PRED_DIR, "predictions_latest.csv"))
    df.to_csv(path, index=False, encoding="utf-8")
    df.to_csv(alias, index=False, encoding="utf-8")
    print(f"✅ Prédictions sauvegardées dans : {path}")
    return path


def push_to_db(csv_path: str, horizon: int) -> Dict[str, Any]:
    """
    Insère en base :
      - 1 ligne dans SalesForecast (entête)
      - N lignes dans ForecastDetail (détails)
    Idempotence : on supprime un éventuel doublon pour le jour courant (store_id=1/menu_item_id=1).
    Retourne un petit résumé utile au pipeline.
    """
    summary = {"inserted_head": 0, "inserted_details": 0, "deleted_today": 0}

    if not (SessionLocal and SalesForecast and ForecastDetail):
        print("ℹ️ DB non disponible — insertion ignorée.")
        return summary

    df = pd.read_csv(csv_path)
    if df.empty:
        print("⚠️ Rien à insérer en base.")
        return summary

    db = SessionLocal()
    try:
        # Supprimer doublons du jour (clé de démo)
        res = db.execute(
            text("DELETE FROM sales_forecasts WHERE date = CURDATE() AND store_id=1 AND menu_item_id=1")
        )
        summary["deleted_today"] = getattr(res, "rowcount", 0) or 0
        db.commit()

        # Entête
        head = SalesForecast(
            date=datetime.utcnow().date(),
            forecast_horizon=horizon,
            predicted_qty=float(df["predicted_sales"].sum()),
            model_version="xgb_v1",
            store_id=1,
            menu_item_id=1,
        )
        db.add(head)
        db.flush()
        summary["inserted_head"] = 1

        # Détails
        detail_rows = [
            {
                "forecast_id": head.id,
                "forecast_date": r["date"],
                "predicted_qty": float(r["predicted_sales"]),
                "forecast_horizon": horizon,
                "model_version": "xgb_v1",
                "store_id": 1,
                "menu_item_id": 1,
            }
            for _, r in df.iterrows()
        ]
        db.execute(insert(ForecastDetail), detail_rows)
        db.commit()
        summary["inserted_details"] = len(detail_rows)
        print(f"💾 {len(detail_rows)} lignes insérées dans ForecastDetail (forecast_id={head.id}).")
    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur SQL : {e}")
    finally:
        db.close()

    return summary


# ============================================================
# 🚀 Main (API pour run_pipeline.py)
# ============================================================
def main(
    insert_db: Optional[bool] = None,
    horizon: Optional[int] = None,
    model_path: Optional[str] = None,
) -> str:
    """
    Exécute la prédiction et retourne le chemin du CSV généré.
    Compatible avec run_pipeline.py : accepte 'insert_db' (bool), 'horizon', 'model_path'.
    """
    hz = int(horizon or DEFAULT_HORIZON)
    do_insert = ENV_PREDICT_INSERT_DB if insert_db is None else bool(insert_db)

    model = load_model(model_path=model_path)
    df_hist = load_dataset()
    df_future = generate_future(df_hist, hz)
    df_feat = prepare_features(df_future)
    df_pred = predict_with_model(model, df_feat)

    csv_path = save_predictions(df_pred)

    if do_insert:
        push_to_db(csv_path, hz)

    print(f"🏁 Prédictions terminées avec succès ({len(df_pred)} lignes).")
    return csv_path


# ============================================================
# 🧪 Entrée CLI
# ============================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--horizon", type=int, default=None, help="Horizon en jours (défaut depuis .env)")
    parser.add_argument("--model_path", type=str, default=None, help="Chemin vers le modèle .json")
    parser.add_argument("--insert_db", type=str, default=None, help="true/false (priorité sur .env)")
    args = parser.parse_args()

    insert_flag: Optional[bool]
    if args.insert_db is None:
        insert_flag = None
    else:
        insert_flag = args.insert_db.strip().lower() in ("1", "true", "yes", "y")

    out_path = main(insert_db=insert_flag, horizon=args.horizon, model_path=args.model_path)
    print(f"👉 Sortie CSV : {out_path}")
