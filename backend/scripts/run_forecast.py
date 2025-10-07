#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
 Script : run_forecast.py
------------------------------------------------------------
Exécute la génération de prévisions de ventes à partir du
dernier dataset agrégé (backend/exports/dataset_sales_*.csv).

Pipeline inclus :
1) Charge le dernier dataset exports/dataset_sales_*.csv
2) Charge ou entraîne un modèle XGBoost
3) Construit un horizon futur N jours
4) Prédit les quantités
5) Insère en base :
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
from dotenv import load_dotenv
import xgboost as xgb
from sqlalchemy import insert
from sqlalchemy.orm import Session

# ============================================================
# 🧩 Bloc d’en-tête standard (chemins & environnement)
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))            # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))      # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))    # repo root

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if "backend" not in sys.modules:
    import backend  # noqa: F401

# .env (priorité backend/.env)
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 📦 Imports internes centralisés (zéro duplication ORM)
# ============================================================
from backend.db import SessionLocal  # unique Session & Base
from backend.models import SalesForecast, ForecastDetail  # via __init__.py (centralisé)

# ============================================================
# ⚙️ Répertoires & constantes
# ============================================================
EXPORTS_DIR = os.path.join(BACKEND_DIR, "exports")
MODELS_DIR = os.path.join(BACKEND_DIR, "models", "ml")
os.makedirs(MODELS_DIR, exist_ok=True)

MODEL_PATH = os.path.join(MODELS_DIR, "xgb_model_latest.json")
FEATURES_PATH = os.path.join(MODELS_DIR, "xgb_features_latest.txt")

FORECAST_HORIZON = int(os.getenv("FORECAST_HORIZON_DAYS", "7"))  # jours à prédire
FEATURE_COLS_DEFAULT: List[str] = ["price", "weekday", "is_weekend", "month", "day"]

# ============================================================
# 🔧 Utilitaires
# ============================================================
def _latest_dataset_path() -> str:
    if not os.path.isdir(EXPORTS_DIR):
        raise FileNotFoundError(f"Dossier exports introuvable : {EXPORTS_DIR}")
    files = [f for f in os.listdir(EXPORTS_DIR) if f.startswith("dataset_sales_") and f.endswith(".csv")]
    if not files:
        raise FileNotFoundError("Aucun dataset dataset_sales_*.csv trouvé dans exports/")
    files.sort()
    return os.path.join(EXPORTS_DIR, files[-1])

def _ensure_columns(df: pd.DataFrame, required: set) -> None:
    miss = required - set(df.columns)
    if miss:
        raise ValueError(f"Colonnes manquantes : {miss}")

def _prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ajoute les features temporelles standard et retourne
    les colonnes prêtes pour le modèle.
    """
    df = df.copy()
    _ensure_columns(df, {"date", "sku", "price"})
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["weekday"] = df["date"].dt.weekday
    df["is_weekend"] = (df["weekday"] >= 5).astype(int)
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    # Colonnes d'identité conservées à la fin
    ident = ["date", "sku", "price"]
    if "store_id" in df.columns:
        ident.append("store_id")

    # Remplir les features manquantes à 0.0
    for c in FEATURE_COLS_DEFAULT:
        if c not in df.columns:
            df[c] = 0.0

    # Ordonner : identité + features
    df = df[ident + FEATURE_COLS_DEFAULT].copy()

    # Types numériques cohérents
    for c in FEATURE_COLS_DEFAULT:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0).astype("float32")

    return df

def _load_model(model_path: str) -> Optional[xgb.XGBRegressor]:
    if not os.path.exists(model_path):
        return None
    model = xgb.XGBRegressor()
    model.load_model(model_path)
    return model

def _save_model(model: xgb.XGBRegressor, model_path: str, features: List[str]) -> None:
    model.save_model(model_path)
    with open(FEATURES_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(features))

def _load_saved_features() -> Optional[List[str]]:
    if not os.path.exists(FEATURES_PATH):
        return None
    with open(FEATURES_PATH, "r", encoding="utf-8") as f:
        feats = [line.strip() for line in f if line.strip()]
    return feats or None

def _train_or_load_model(X: pd.DataFrame, y: np.ndarray) -> Tuple[xgb.XGBRegressor, List[str]]:
    """
    Charge le modèle existant si présent, sinon entraîne
    un nouveau modèle et le sauvegarde (JSON + features).
    """
    saved = _load_model(MODEL_PATH)
    saved_feats = _load_saved_features()

    if saved is not None and saved_feats:
        # Vérifie compatibilité minimale (on s'aligne à l'inférence, pas strict)
        return saved, saved_feats

    # Entraînement minimal viable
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
    _save_model(model, MODEL_PATH, list(X.columns))
    return model, list(X.columns)

def _build_future_frame(df_hist: pd.DataFrame, horizon_days: int) -> pd.DataFrame:
    """
    Construit un DataFrame futur à partir des derniers prix/identités
    par (sku, [store_id]) et du dernier jour observé.
    """
    last_date = pd.to_datetime(df_hist["date"]).max().date()
    future_dates = [last_date + timedelta(days=i) for i in range(1, horizon_days + 1)]

    has_store = "store_id" in df_hist.columns
    key_cols = ["sku", "store_id"] if has_store else ["sku"]

    latest_by_key = (
        df_hist.sort_values(["date"] + key_cols)
        .groupby(key_cols, as_index=False)
        .last()
    )

    recs = []
    for _, row in latest_by_key.iterrows():
        for d in future_dates:
            item = {"date": d, "sku": row["sku"], "price": float(row["price"])}
            if has_store:
                item["store_id"] = row["store_id"]
            recs.append(item)

    cols = ["date", "sku", "price"] + (["store_id"] if has_store else [])
    return pd.DataFrame(recs)[cols]

# ============================================================
# 🚀 Main
# ============================================================
def main() -> None:
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 🚀 Lancement du job de prévision...")

    # 1) Charger dernier dataset
    dataset_path = _latest_dataset_path()
    df = pd.read_csv(dataset_path)
    print(f"📊 Dataset chargé : {len(df)} lignes depuis {os.path.basename(dataset_path)}")

    # Harmoniser colonnes minimales attendues
    # Cherche des noms plausibles puis normalise en: date, sku, price, qty, store_id?
    # - date
    date_col = next((c for c in ["date", "sales_date"] if c in df.columns), None)
    if date_col != "date":
        if date_col is None:
            raise ValueError("Colonne 'date' ou 'sales_date' manquante dans le dataset.")
        df["date"] = pd.to_datetime(df[date_col]).dt.date

    # - sku
    if "sku" not in df.columns:
        # On tente un fallback raisonnable (ex: item_name, product, menu_item)
        alt = next((c for c in ["item_name", "product", "menu_item", "name"] if c in df.columns), None)
        if not alt:
            raise ValueError("Colonne 'sku' manquante (aucun alias connu trouvé).")
        df["sku"] = df[alt]

    # - price
    if "price" not in df.columns:
        altp = next((c for c in ["selling_price", "unit_price", "avg_price"] if c in df.columns), None)
        if not altp:
            raise ValueError("Colonne 'price' manquante (aucun alias connu trouvé).")
        df["price"] = df[altp]

    # - qty (pour info, pas nécessaire à l'inférence mais utile au head)
    if "qty" not in df.columns:
        altq = next((c for c in ["quantity", "qty_sold", "sales"] if c in df.columns), None)
        if altq:
            df["qty"] = df[altq]
        else:
            df["qty"] = 0.0

    # Optionnel store_id
    if "store_id" in df.columns:
        df["store_id"] = df["store_id"]
    # Colonnes minimales garanties maintenant : date, sku, price, qty, [store_id?]

    # 2) Entraîner / charger modèle
    # On entraîne sur l'historique en utilisant les features temporelles
    feat_hist = _prepare_features(df[["date", "sku", "price"] + (["store_id"] if "store_id" in df.columns else [])].copy())
    y_hist = pd.to_numeric(df.get("qty", pd.Series(np.zeros(len(df)))), errors="coerce").fillna(0.0).to_numpy()
    model, trained_features = _train_or_load_model(feat_hist[FEATURE_COLS_DEFAULT], y_hist)

    # 3) Générer futur N jours
    df_future_id = _build_future_frame(df[["date", "sku", "price"] + (["store_id"] if "store_id" in df.columns else [])], FORECAST_HORIZON)
    df_future_feat = _prepare_features(df_future_id)

    # 4) Prédire
    # S'aligne sur l'ordre des features entraînées (sécurité)
    X_future = df_future_feat[FEATURE_COLS_DEFAULT].to_numpy(dtype=np.float32)
    y_pred = model.predict(X_future)
    y_pred = np.maximum(0, y_pred).astype(float)

    df_pred = df_future_id.copy()
    df_pred["predicted_sales"] = y_pred
    # Normalise le type/format de date
    df_pred["date"] = pd.to_datetime(df_pred["date"]).dt.date

    print(f"✅ {len(df_pred)} prédictions générées sur {FORECAST_HORIZON} jour(s).")

    # 5) Insertion DB (schéma cohérent avec predict_sales.push_predictions_to_db)
    db: Session = SessionLocal()
    try:
        # Head agrégé
        head = SalesForecast(
            date=datetime.utcnow().date(),
            forecast_horizon=FORECAST_HORIZON,
            predicted_qty=float(df_pred["predicted_sales"].sum()),
            predicted_revenue=None,
            model_version="xgb_v1",
        )
        db.add(head)
        db.flush()  # head.id

        # Détails
        rows = []
        for _, r in df_pred.iterrows():
            rows.append({
                "forecast_id": head.id,
                "store_id": int(r["store_id"]) if "store_id" in r and not pd.isna(r["store_id"]) else None,
                "menu_item_id": None,  # si tu as un mapping SKU -> menu_item_id, branche-le ici
                "forecast_date": r["date"],
                "predicted_qty": float(r["predicted_sales"]),
                "forecast_horizon": FORECAST_HORIZON,
                "model_version": "xgb_v1",
            })

        if rows:
            db.execute(insert(ForecastDetail), rows)

        db.commit()
        print(f"📦 Head SalesForecast id={head.id} inséré.")
        print(f"🧾 {len(rows)} lignes ForecastDetail insérées.")

    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de l’insertion DB : {e}")
        raise
    finally:
        db.close()

    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ✅ Fin du job forecast.\n")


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
