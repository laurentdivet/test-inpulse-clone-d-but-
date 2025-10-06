#!/usr/bin/env python3
"""
===============================================================
 Script : train_model.py
---------------------------------------------------------------
🎯 Entraîne un modèle XGBoost à partir du dataset généré par
`prepare_dataset.py` et sauvegarde le modèle entraîné dans :
    backend/models/ml/xgb_model_latest.json

Étapes :
1️⃣ Chargement du dataset CSV le plus récent
2️⃣ Préparation des features temporelles et numériques
3️⃣ Entraînement du modèle XGBoost
4️⃣ Évaluation simple (RMSE)
5️⃣ Sauvegarde du modèle au format JSON
===============================================================
"""

import os
import pandas as pd
import xgboost as xgb
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
from dotenv import load_dotenv

# ============================================================
# ⚙️ Configuration & chemins absolus
# ============================================================
load_dotenv()

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "../.."))
EXPORT_DIR = os.path.join(PROJECT_ROOT, "backend", "exports")
MODEL_DIR = os.path.join(PROJECT_ROOT, "backend", "models", "ml")

os.makedirs(EXPORT_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

# ============================================================
# 1️⃣ — Chargement du dataset
# ============================================================
def load_dataset(latest_only: bool = True) -> pd.DataFrame:
    """Charge le dernier dataset généré par prepare_dataset.py (chemin absolu)."""
    files = [
        f for f in os.listdir(EXPORT_DIR)
        if f.startswith("dataset_sales_") and f.endswith(".csv")
    ]
    if not files:
        raise FileNotFoundError(f"❌ Aucun dataset trouvé dans {EXPORT_DIR}")

    latest_file = sorted(files)[-1] if latest_only else files[0]
    path = os.path.join(EXPORT_DIR, latest_file)
    path = os.path.abspath(path)

    print(f"📥 Chargement du dataset : {path}")
    df = pd.read_csv(path, parse_dates=["date"])
    if df.empty:
        raise ValueError("⚠️ Le dataset chargé est vide !")

    df = df.dropna(subset=["qty", "price"])
    df = df[(df["qty"] >= 0) & (df["price"] >= 0)]
    print(f"📊 Dataset chargé avec {len(df)} lignes.")
    return df

# ============================================================
# 2️⃣ — Préparation des features
# ============================================================
def prepare_features(df: pd.DataFrame):
    """Construit les features pour l’entraînement XGBoost."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["weekday"] = df["date"].dt.weekday
    df["is_weekend"] = (df["weekday"] >= 5).astype(int)
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    expected = {"price", "qty"}
    if missing := expected - set(df.columns):
        raise ValueError(f"⚠️ Colonnes manquantes : {missing}")

    X = df[["price", "weekday", "is_weekend", "month", "day"]]
    y = df["qty"]

    print(f"🧮 Features prêtes ({X.shape[0]} lignes, {X.shape[1]} colonnes).")
    return X, y

# ============================================================
# 3️⃣ — Entraînement du modèle
# ============================================================
def train_xgboost(X, y):
    """Entraîne le modèle XGBoost et retourne (modèle, rmse)."""
    if X.empty or y.empty:
        raise ValueError("⚠️ Données vides pour XGBoost.")

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = xgb.XGBRegressor(
        objective="reg:squarederror",
        n_estimators=200,
        max_depth=5,
        learning_rate=0.1,
        subsample=0.9,
        colsample_bytree=0.9,
        reg_lambda=1.0,
        reg_alpha=0.1,
        random_state=42,
        n_jobs=-1,
    )

    print("🤖 Entraînement du modèle XGBoost en cours…")
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    rmse = mean_squared_error(y_test, y_pred) ** 0.5
    print(f"📊 RMSE (Root Mean Squared Error) = {rmse:.3f}")
    return model, rmse

# ============================================================
# 4️⃣ — Sauvegarde du modèle
# ============================================================
def save_model(model, rmse: float) -> str:
    """Sauvegarde le modèle au format JSON et met à jour l’alias latest."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    model_path = os.path.join(MODEL_DIR, f"xgb_model_{timestamp}.json")
    latest_path = os.path.join(MODEL_DIR, "xgb_model_latest.json")

    try:
        model.save_model(model_path)
        model.save_model(latest_path)
        print(f"✅ Modèle sauvegardé : {model_path} (RMSE={rmse:.3f})")
        print(f"📁 Alias mis à jour : {latest_path}")
        return os.path.abspath(model_path)
    except Exception as e:
        raise RuntimeError(f"💥 Erreur de sauvegarde du modèle : {e}")

# ============================================================
# 5️⃣ — Main (intégré pipeline)
# ============================================================
def main(dataset_path: str | None = None) -> str:
    """
    Entraîne un modèle XGBoost à partir d’un dataset fourni
    ou du plus récent export de prepare_dataset.py.
    """
    try:
        if dataset_path and os.path.exists(dataset_path):
            dataset_path = os.path.abspath(dataset_path)
            print(f"📦 Dataset spécifié : {dataset_path}")
            df = pd.read_csv(dataset_path, parse_dates=["date"])
        else:
            df = load_dataset()

        X, y = prepare_features(df)
        model, rmse = train_xgboost(X, y)
        model_path = save_model(model, rmse)
        print("🏁 Entraînement terminé avec succès.")
        return model_path
    except Exception as e:
        print(f"❌ Erreur durant l’entraînement du modèle : {e}")
        raise

# ============================================================
# 6️⃣ — CLI Debug
# ============================================================
if __name__ == "__main__":
    path = main()
    print(f"📂 Modèle disponible ici : {path}")
