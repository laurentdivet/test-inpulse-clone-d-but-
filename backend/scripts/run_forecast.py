#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧱 Script : run_forecast.py
------------------------------------------------------------
Exécute la génération de prévisions de ventes à partir du
dernier dataset agrégé (backend/exports/dataset_sales_*.csv).

Pipeline inclus :
1️⃣ Charge le dernier dataset exports/dataset_sales_*.csv
2️⃣ Charge ou entraîne un modèle XGBoost
3️⃣ Construit un horizon futur N jours
4️⃣ Prédit les quantités
5️⃣ Insère en base :
   - SalesForecast (head agrégé)
   - ForecastDetail (lignes détaillées)
============================================================
"""

import os
import sys
from datetime import datetime, timedelta
from typing import Optional, Tuple, List

import numpy as np
import pandas as pd
import xgboost as xgb
from dotenv import load_dotenv
from sqlalchemy import insert
from sqlalchemy.orm import Session

# ============================================================
# 🧩 Bloc d’en-tête standard
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))       # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..")) # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Chargement .env
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 📦 Imports internes
# ============================================================
try:
    from backend.db import SessionLocal
    from backend.models import SalesForecast, ForecastDetail
except Exception as e:
    print(f"❌ Erreur d'import backend : {e}")
    print("💡 Vérifie ton PYTHONPATH (ex: export PYTHONPATH=.:$PYTHONPATH)")
    sys.exit(1)

# ============================================================
# ⚙️ Constantes
# ============================================================
EXPORTS_DIR = os.path.join(BACKEND_DIR, "exports")
MODELS_DIR = os.path.join(BACKEND_DIR, "models", "ml")
os.makedirs(MODELS_DIR, exist_ok=True)

MODEL_PATH = os.path.join(MODELS_DIR, "xgb_model_latest.json")
FEATURES_PATH = os.path.join(MODELS_DIR, "xgb_features_latest.txt")

FORECAST_HORIZON = int(os.getenv("FORECAST_HORIZON_DAYS", "7"))
FEATURE_COLS_DEFAULT: List[str] = ["price", "weekday", "is_weekend", "month", "day"]

# ============================================================
# 🔧 Utilitaires
# ============================================================
def _latest_dataset_path() -> str:
    """Retourne le chemin du dernier dataset dataset_sales_*.csv"""
    if not os.path.isdir(EXPORTS_DIR):
        raise FileNotFoundError(f"Dossier exports introuvable : {EXPORTS_DIR}")
    files = [f for f in os.listdir(EXPORTS_DIR) if f.startswith("dataset_sales_") and f.endswith(".csv")]
    if not files:
        raise FileNotFoundError("Aucun dataset dataset_sales_*.csv trouvé dans exports/")
    files.sort()
    return os.path.join(EXPORTS_DIR, files[-1])

def _ensure_columns(df: pd.DataFrame, required: set) -> None:
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes : {missing}")

def _prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les variables temporelles standardisées"""
    df = df.copy()
    _ensure_columns(df, {"date", "sku", "price"})
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["weekday"] = df["date"].dt.weekday
    df["is_weekend"] = (df["weekday"] >= 5).astype(int)
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    for col in FEATURE_COLS_DEFAULT:
        if col not in df.columns:
            df[col] = 0.0

    df[FEATURE_COLS_DEFAULT] = df[FEATURE_COLS_DEFAULT].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    return df

def _load_model() -> Optional[xgb.XGBRegressor]:
    if not os.path.exists(MODEL_PATH):
        return None
    model = xgb.XGBRegressor()
    model.load_model(MODEL_PATH)
    print(f"✅ Modèle chargé depuis {MODEL_PATH}")
    return model

def _save_model(model: xgb.XGBRegressor, features: List[str]) -> None:
    model.save_model(MODEL_PATH)
    with open(FEATURES_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(features))
    print(f"💾 Modèle sauvegardé → {MODEL_PATH}")

def _train_or_load_model(X: pd.DataFrame, y: np.ndarray) -> Tuple[xgb.XGBRegressor, List[str]]:
    """Charge un modèle existant ou entraîne un nouveau modèle XGBoost"""
    model = _load_model()
    if model is not None and os.path.exists(FEATURES_PATH):
        with open(FEATURES_PATH, "r", encoding="utf-8") as f:
            feats = [line.strip() for line in f if line.strip()]
        print("🧩 Modèle pré-entraîné détecté, réutilisation.")
        return model, feats

    print("🧠 Entraînement d’un nouveau modèle XGBoost...")
    model = xgb.XGBRegressor(
        n_estimators=200,
        learning_rate=0.1,
        max_depth=4,
        subsample=0.9,
        colsample_bytree=0.9,
        random_state=42,
        n_jobs=0,
    )
    model.fit(X.to_numpy(dtype=np.float32), y.astype(np.float32))
    _save_model(model, list(X.columns))
    return model, list(X.columns)

def _build_future_frame(df_hist: pd.DataFrame, horizon_days: int) -> pd.DataFrame:
    """Construit un DataFrame futur pour prédiction"""
    last_date = pd.to_datetime(df_hist["date"]).max().date()
    future_dates = [last_date + timedelta(days=i) for i in range(1, horizon_days + 1)]

    has_store = "store_id" in df_hist.columns
    key_cols = ["sku", "store_id"] if has_store else ["sku"]

    latest = df_hist.sort_values(["date"] + key_cols).groupby(key_cols, as_index=False).last()

    records = []
    for _, row in latest.iterrows():
        for d in future_dates:
            item = {"date": d, "sku": row["sku"], "price": float(row["price"])}
            if has_store:
                item["store_id"] = row["store_id"]
            records.append(item)

    return pd.DataFrame(records)

# ============================================================
# 🚀 Main pipeline
# ============================================================
def main() -> None:
    start_time = datetime.now()
    print(f"[{start_time:%Y-%m-%d %H:%M:%S}] 🚀 Lancement du job de prévision...")

    # 1️⃣ Charger dernier dataset
    dataset_path = _latest_dataset_path()
    df = pd.read_csv(dataset_path)
    print(f"📊 Dataset chargé ({len(df)} lignes) : {os.path.basename(dataset_path)}")

    # Normalisation colonnes minimales
    if "date" not in df.columns and "sales_date" in df.columns:
        df["date"] = pd.to_datetime(df["sales_date"])
    if "sku" not in df.columns:
        alt = next((c for c in ["item_name", "product", "menu_item", "name"] if c in df.columns), None)
        if not alt:
            raise ValueError("Colonne 'sku' manquante.")
        df["sku"] = df[alt]
    if "price" not in df.columns:
        altp = next((c for c in ["selling_price", "unit_price"] if c in df.columns), None)
        if not altp:
            raise ValueError("Colonne 'price' manquante.")
        df["price"] = df[altp]
    if "qty" not in df.columns:
        df["qty"] = 0.0

    # 2️⃣ Entraînement ou chargement modèle
    feat_hist = _prepare_features(df[["date", "sku", "price"] + (["store_id"] if "store_id" in df.columns else [])])
    y_hist = pd.to_numeric(df["qty"], errors="coerce").fillna(0.0).to_numpy()
    model, trained_features = _train_or_load_model(feat_hist[FEATURE_COLS_DEFAULT], y_hist)

    # 3️⃣ Générer horizon futur
    df_future = _build_future_frame(df, FORECAST_HORIZON)
    df_future_feat = _prepare_features(df_future)

    # 4️⃣ Prédire
    X_future = df_future_feat[FEATURE_COLS_DEFAULT].to_numpy(dtype=np.float32)
    y_pred = np.maximum(0, model.predict(X_future))

    df_future["predicted_sales"] = y_pred
    df_future["date"] = pd.to_datetime(df_future["date"]).dt.date

    print(f"✅ {len(df_future)} prédictions générées ({FORECAST_HORIZON} jours).")

    # 5️⃣ Insertion en base
    db: Session = SessionLocal()
    try:
        forecast_head = SalesForecast(
            date=datetime.utcnow().date(),
            forecast_horizon=FORECAST_HORIZON,
            predicted_qty=float(df_future["predicted_sales"].sum()),
            predicted_revenue=None,
            model_version="xgb_v1",
        )
        db.add(forecast_head)
        db.flush()

        details = [
            {
                "forecast_id": forecast_head.id,
                "store_id": int(r["store_id"]) if "store_id" in r and not pd.isna(r["store_id"]) else None,
                "menu_item_id": None,
                "forecast_date": r["date"],
                "predicted_qty": float(r["predicted_sales"]),
                "forecast_horizon": FORECAST_HORIZON,
                "model_version": "xgb_v1",
            }
            for _, r in df_future.iterrows()
        ]

        db.execute(insert(ForecastDetail), details)
        db.commit()
        print(f"📦 SalesForecast id={forecast_head.id} inséré.")
        print(f"🧾 {len(details)} lignes ForecastDetail insérées.")
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de l’insertion DB : {e}")
        raise
    finally:
        db.close()

    duration = (datetime.now() - start_time).total_seconds()
    print(f"🏁 Fin du job forecast — durée : {duration:.2f}s\n")

# ============================================================
# 🧪 CLI
# ============================================================
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 Interruption utilisateur.")
        sys.exit(130)
    except Exception as e:
        print(f"💥 Erreur critique : {e}")
        sys.exit(1)
