#!/usr/bin/env python3
# -*- coding: utf-8 -*-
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
import sys
from datetime import datetime
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
from dotenv import load_dotenv

# ============================================================
# ⚙️ Configuration & chemins
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))            # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))      # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))    # racine projet
EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
MODEL_DIR = os.path.join(BACKEND_DIR, "models", "ml")

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# Chargement du .env (priorité backend > racine)
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

os.makedirs(EXPORT_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)


# ============================================================
# 🧠 1️⃣ — Chargement du dataset
# ============================================================
def load_dataset(latest_only: bool = True) -> pd.DataFrame:
    """Charge le dataset le plus récent généré par `prepare_dataset.py`."""
    files = [
        f for f in os.listdir(EXPORT_DIR)
        if f.startswith("dataset_sales_") and f.endswith(".csv")
    ]
    if not files:
        raise FileNotFoundError(f"❌ Aucun dataset trouvé dans {EXPORT_DIR}")

    latest_file = sorted(files)[-1] if latest_only else files[0]
    path = os.path.join(EXPORT_DIR, latest_file)

    print(f"📥 Chargement du dataset : {path}")
    df = pd.read_csv(path)

    if df.empty:
        raise ValueError("⚠️ Le dataset chargé est vide.")

    # Vérifie que la colonne de date existe
    if "date" not in df.columns:
        alt_date = next((c for c in ["sales_date", "day", "timestamp"] if c in df.columns), None)
        if alt_date:
            df.rename(columns={alt_date: "date"}, inplace=True)
        else:
            raise ValueError("❌ Aucune colonne de date trouvée dans le dataset.")

    # Harmonisation des noms
    if "quantity" in df.columns and "qty" not in df.columns:
        df.rename(columns={"quantity": "qty"}, inplace=True)

    # Nettoyage basique
    df = df.dropna(subset=["price", "qty"], how="any")
    df = df[(df["price"] >= 0) & (df["qty"] >= 0)]
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    print(f"📊 Dataset chargé : {len(df)} lignes, {len(df.columns)} colonnes.")
    return df


# ============================================================
# 🧩 2️⃣ — Préparation des features
# ============================================================
def prepare_features(df: pd.DataFrame):
    """Construit les features temporelles et numériques pour XGBoost."""
    df = df.copy()

    if "date" not in df.columns:
        raise ValueError("❌ Colonne 'date' absente du dataset.")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["weekday"] = df["date"].dt.weekday
    df["is_weekend"] = (df["weekday"] >= 5).astype(int)
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    expected = {"price", "qty"}
    missing = expected - set(df.columns)
    if missing:
        raise ValueError(f"⚠️ Colonnes manquantes : {missing}")

    X = df[["price", "weekday", "is_weekend", "month", "day"]]
    y = df["qty"].astype(float)

    print(f"🧮 Features prêtes ({X.shape[0]} lignes, {X.shape[1]} colonnes).")
    return X, y


# ============================================================
# 🤖 3️⃣ — Entraînement du modèle XGBoost
# ============================================================
def train_xgboost(X: pd.DataFrame, y: pd.Series):
    """Entraîne un modèle XGBoost et retourne (model, rmse)."""
    if X.empty or y.empty:
        raise ValueError("⚠️ Données vides pour l’entraînement.")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = xgb.XGBRegressor(
        objective="reg:squarederror",
        n_estimators=250,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.9,
        colsample_bytree=0.9,
        reg_lambda=1.0,
        reg_alpha=0.3,
        random_state=42,
        n_jobs=-1,
        tree_method="hist",
        verbosity=0,
    )

    print("🤖 Entraînement du modèle XGBoost…")
    model.fit(X_train, y_train)

    # Évaluation du modèle (RMSE universel)
    y_pred = model.predict(X_test)
    try:
        rmse = mean_squared_error(y_test, y_pred, squared=False)
    except TypeError:
        # Compatibilité avec anciennes versions de scikit-learn
        rmse = mean_squared_error(y_test, y_pred) ** 0.5

    print(f"📊 RMSE (Root Mean Squared Error) = {rmse:.3f}")

    if hasattr(model, "feature_names_in_"):
        print(f"🧩 Features utilisées : {list(model.feature_names_in_)}")

    return model, rmse


# ============================================================
# 💾 4️⃣ — Sauvegarde du modèle
# ============================================================
def save_model(model: xgb.XGBRegressor, rmse: float) -> str:
    """Sauvegarde le modèle au format JSON + met à jour l’alias latest."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    model_filename = f"xgb_model_{timestamp}.json"
    model_path = os.path.join(MODEL_DIR, model_filename)
    latest_path = os.path.join(MODEL_DIR, "xgb_model_latest.json")

    try:
        model.save_model(model_path)
        # Mise à jour atomique de l’alias “latest”
        tmp_latest = latest_path + ".tmp"
        model.save_model(tmp_latest)
        os.replace(tmp_latest, latest_path)

        print(f"✅ Modèle sauvegardé : {model_path}")
        print(f"📎 Alias mis à jour : {latest_path}")
        print(f"📈 RMSE final : {rmse:.3f}")
        return os.path.abspath(model_path)
    except Exception as e:
        raise RuntimeError(f"💥 Erreur de sauvegarde du modèle : {e}") from e


# ============================================================
# 🚀 5️⃣ — Main (intégré au pipeline)
# ============================================================
def main(dataset_path: str | None = None) -> str:
    """Pipeline complet d’entraînement du modèle XGBoost."""
    try:
        if dataset_path and os.path.exists(dataset_path):
            print(f"📦 Dataset spécifié : {dataset_path}")
            df = pd.read_csv(dataset_path)
        else:
            df = load_dataset()

        X, y = prepare_features(df)
        model, rmse = train_xgboost(X, y)
        model_path = save_model(model, rmse)

        print("🏁 Entraînement terminé avec succès ✅")
        return model_path

    except Exception as e:
        print(f"❌ Erreur durant l’entraînement du modèle : {e}")
        raise


# ============================================================
# 🧪 6️⃣ — CLI (debug local)
# ============================================================
if __name__ == "__main__":
    try:
        model_path = main()
        print(f"📂 Modèle disponible ici : {model_path}")
    except Exception as e:
        print(f"💥 Échec : {e}")
