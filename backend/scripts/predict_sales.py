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
4️⃣ Sauvegarde au format CSV + export éventuel vers la base
==============================================================
"""

from __future__ import annotations
import os
import sys
import pandas as pd
import xgboost as xgb
from datetime import datetime
from dotenv import load_dotenv
from typing import Optional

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

dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

os.makedirs(PREDICT_DIR, exist_ok=True)

PREDICT_INSERT_DB = os.getenv("PREDICT_INSERT_DB", "false").lower() == "true"

# ============================================================
# 🔍 Fonctions internes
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
# 🤖 Génération des prédictions
# ============================================================

def predict_sales(model_path: Optional[str] = None, dataset_path: Optional[str] = None) -> str:
    """
    Charge le modèle XGBoost et le dataset pour générer les prévisions.
    Retourne le chemin absolu du fichier CSV généré.
    """
    model_path = model_path or _get_latest_model()
    dataset_path = dataset_path or _get_latest_dataset()

    print(f"📦 Chargement du modèle : {model_path}")
    model = xgb.XGBRegressor()
    model.load_model(model_path)

    print(f"📊 Chargement du dataset : {dataset_path}")
    df = pd.read_csv(dataset_path)

    # Vérifications
    required_cols = ["price", "weekday", "is_weekend", "month", "day"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"❌ Colonnes manquantes dans le dataset : {missing}")

    X = df[required_cols]

    print("🤖 Génération des prévisions...")
    df["predicted_quantity"] = model.predict(X).clip(min=0).round(2)
    df["predicted_revenue"] = (df["predicted_quantity"] * df["price"]).round(2)

    # ✅ Harmonisation de la colonne date
    if "date" not in df.columns:
        df["date"] = datetime.now().strftime("%Y-%m-%d")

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
    # 🗄️ Insertion en base (optionnelle)
    # ========================================================
    if PREDICT_INSERT_DB:
        try:
            from backend.db import SessionLocal
            from backend.models.sales_forecast import SalesForecast

            db = SessionLocal()
            print("🗄️ Insertion des prévisions dans la base (sales_forecasts)...")

            for _, row in df.iterrows():
                forecast = SalesForecast(
                    store_id=int(row["store_id"]) if "store_id" in row else 1,
                    menu_item_id=int(row["menu_item_id"]) if "menu_item_id" in row else 1,
                    date=pd.to_datetime(row["date"]).date(),
                    predicted_quantity=float(row["predicted_quantity"]),
                    predicted_revenue=float(row["predicted_revenue"]),
                    confidence=None,
                )
                db.add(forecast)

            db.commit()
            print("✅ Insertion terminée avec succès dans la base.")
        except Exception as e:
            print(f"⚠️ Erreur lors de l’insertion SQL : {e}")
        finally:
            try:
                db.close()
            except Exception:
                pass

    return os.path.abspath(pred_path)

# ============================================================
# 🧪 Mode CLI
# ============================================================

if __name__ == "__main__":
    try:
        output_path = predict_sales()
        print(f"\n📈 Fichier de prédictions généré : {output_path}")
    except Exception as e:
        print(f"💥 Erreur dans predict_sales.py : {e}")
