#!/usr/bin/env python3
"""
============================================================
Script : predict_sales.py
------------------------------------------------------------
🎯 Génère les prévisions de ventes à partir du modèle XGBoost
et du dernier dataset exporté par `prepare_dataset.py`.

Étapes :
1️⃣ Chargement du modèle entraîné (xgb_model_latest.json)
2️⃣ Chargement du dataset des ventes récentes
3️⃣ Préparation des features futures
4️⃣ Génération des prédictions
5️⃣ Sauvegarde CSV dans backend/exports/predictions/
6️⃣ Retourne le chemin du CSV généré (ou dict pour compat pipeline)
============================================================
"""

import os
import sys
import pandas as pd
import xgboost as xgb
from datetime import datetime, timedelta
from dotenv import load_dotenv

# ============================================================
# ⚙️  Chemins & environnement
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))          # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))    # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))  # racine projet

# Ajouter backend au PYTHONPATH
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# Charger le .env
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)
else:
    print("⚠️ Aucun fichier .env trouvé. Utilisation des variables système.")

# Répertoires
EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
MODEL_DIR = os.path.join(BACKEND_DIR, "models", "ml")
PREDICTIONS_DIR = os.path.join(EXPORT_DIR, "predictions")

os.makedirs(PREDICTIONS_DIR, exist_ok=True)

# ============================================================
# 🧠 Fonctions principales
# ============================================================
def load_latest_dataset() -> pd.DataFrame:
    """Charge le dernier dataset généré par prepare_dataset.py."""
    files = [
        f for f in os.listdir(EXPORT_DIR)
        if f.startswith("dataset_sales_") and f.endswith(".csv")
    ]
    if not files:
        raise FileNotFoundError("❌ Aucun dataset_sales_*.csv trouvé dans backend/exports")

    latest_file = sorted(files)[-1]
    path = os.path.join(EXPORT_DIR, latest_file)
    print(f"📥 Chargement du dataset : {path}")
    df = pd.read_csv(path, parse_dates=["date"])
    if df.empty:
        raise ValueError("Dataset vide — impossible de prédire.")
    return df


def load_latest_model() -> xgb.XGBRegressor:
    """Charge le modèle XGBoost le plus récent."""
    latest_path = os.path.join(MODEL_DIR, "xgb_model_latest.json")
    if not os.path.exists(latest_path):
        raise FileNotFoundError(f"❌ Modèle introuvable : {latest_path}")

    model = xgb.XGBRegressor()
    model.load_model(latest_path)
    print(f"✅ Modèle chargé depuis : {latest_path}")
    return model


def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    """Prépare les features nécessaires à la prédiction."""
    df = df.copy()
    df["weekday"] = pd.to_datetime(df["date"]).dt.weekday
    df["is_weekend"] = (df["weekday"] >= 5).astype(int)
    df["month"] = pd.to_datetime(df["date"]).dt.month
    df["day"] = pd.to_datetime(df["date"]).dt.day
    features = ["price", "weekday", "is_weekend", "month", "day"]
    return df[["date", "sku"] + features]


def predict_future_sales(model: xgb.XGBRegressor, df: pd.DataFrame) -> pd.DataFrame:
    """Génère les prédictions et retourne un DataFrame."""
    feature_cols = ["price", "weekday", "is_weekend", "month", "day"]
    X = df[feature_cols]
    y_pred = model.predict(X)
    result = df.copy()
    result["predicted_sales"] = y_pred
    return result


def save_predictions(df: pd.DataFrame) -> str:
    """Sauvegarde le fichier CSV de prédictions."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    csv_name = f"predictions_{timestamp}.csv"
    csv_path = os.path.join(PREDICTIONS_DIR, csv_name)

    df.to_csv(csv_path, index=False, encoding="utf-8")
    print(f"✅ Prédictions sauvegardées → {csv_path}")

    # Alias constant
    latest_path = os.path.join(PREDICTIONS_DIR, "predictions_latest.csv")
    df.to_csv(latest_path, index=False, encoding="utf-8")
    print(f"📎 Alias mis à jour : {latest_path}")

    return os.path.abspath(csv_path)


# ============================================================
# 🚀 Main
# ============================================================
def main(model_path: str | None = None, upsert_db: bool = False):
    """
    Génère les prévisions à partir du modèle XGBoost.
    Retourne un dict compatible avec le pipeline :
        {"csv_path": <chemin>, "row_count": <int>}
    """
    try:
        # Chargement du modèle
        model = load_latest_model() if not model_path else xgb.XGBRegressor()
        if model_path:
            model.load_model(model_path)
            print(f"✅ Modèle personnalisé chargé : {model_path}")

        # Chargement du dataset
        df = load_latest_dataset()
        df_features = prepare_features(df)

        # Prédictions
        print("🤖 Génération des prédictions en cours…")
        df_pred = predict_future_sales(model, df_features)

        # Sauvegarde CSV
        csv_path = save_predictions(df_pred)

        print(f"🏁 Prédictions terminées ({len(df_pred)} lignes).")
        return {"csv_path": csv_path, "row_count": len(df_pred)}

    except Exception as e:
        print(f"💥 Erreur dans predict_sales : {e}")
        raise


# ============================================================
# 🧪 CLI Debug
# ============================================================
if __name__ == "__main__":
    result = main()
    print(f"📊 Fichier CSV disponible ici : {result['csv_path']}")
