#!/usr/bin/env python3
"""
Script : run_forecast.py
------------------------
Ce script exécute la génération de prévisions de ventes
pour le projet Inpulse-AI Clone à partir du dataset agrégé.

Étapes :
1️⃣ Charge le dataset préparé (exports/dataset_sales_*.csv)
2️⃣ Entraîne un modèle XGBoost (ou recharge un modèle existant)
3️⃣ Génère les prévisions futures
4️⃣ Insère les résultats dans `sales_forecasts` et `forecast_details`
"""

import os
import sys
import pandas as pd
import joblib
from datetime import datetime
from dotenv import load_dotenv
from xgboost import XGBRegressor
from sqlalchemy.orm import Session

# === Préparer environnement d’exécution ===
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if BACKEND_DIR not in sys.path:
    sys.path.append(BACKEND_DIR)

# === Imports internes ===
from db import SessionLocal
from models.sales_forecast import SalesForecast
from models.forecast_details import ForecastDetail
from models.menu_item import MenuItem

# === Charger les variables d’environnement ===
load_dotenv()

# === Répertoires ===
EXPORTS_DIR = os.path.join(BACKEND_DIR, "exports")
MODELS_DIR = os.path.join(BACKEND_DIR, "models")
os.makedirs(MODELS_DIR, exist_ok=True)

MODEL_PATH = os.path.join(MODELS_DIR, "sales_forecast_model.pkl")
FEATURES_PATH = os.path.join(MODELS_DIR, "sales_forecast_features.pkl")
FORECAST_HORIZON = 7  # jours à prédire

print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 🚀 Lancement du job de prévision...")

# ==========================================================
# Étape 1 : Chargement du dataset
# ==========================================================
csv_files = [f for f in os.listdir(EXPORTS_DIR) if f.startswith("dataset_sales_")]
if not csv_files:
    print("❌ Aucun dataset trouvé dans exports/.")
    sys.exit(1)

latest_csv = sorted(csv_files)[-1]
dataset_path = os.path.join(EXPORTS_DIR, latest_csv)

df = pd.read_csv(dataset_path)
print(f"📊 Dataset chargé : {len(df)} lignes depuis {latest_csv}")
print(f"📋 Colonnes détectées : {list(df.columns)}")

# --- Détection automatique de la colonne de ventes ---
possible_targets = [
    "sales", "sales_amount", "total_sales",
    "total_revenue", "amount", "revenue", "quantity"
]
target_col = next((col for col in possible_targets if col in df.columns), None)

if not target_col:
    print(f"❌ Aucune colonne de ventes trouvée dans le dataset.")
    print(f"👉 Colonnes disponibles : {list(df.columns)}")
    sys.exit(1)

print(f"✅ Colonne de ventes détectée : {target_col}")

# --- Sélection des features disponibles ---
available_features = [
    c for c in ["avg_temp", "rain_mm", "year", "month", "week", "day_of_week", "is_weekend", "weekday"]
    if c in df.columns
]

if not available_features:
    print("⚠️ Aucune feature trouvée — ajout automatique de weekday depuis sales_date.")
    if "sales_date" in df.columns:
        df["weekday"] = pd.to_datetime(df["sales_date"]).dt.dayofweek
        available_features = ["weekday"]

df = df.dropna(subset=available_features + [target_col])
X = df[available_features]
y = df[target_col]

# ==========================================================
# Étape 2 : Entraînement ou chargement du modèle
# ==========================================================
if os.path.exists(MODEL_PATH) and os.path.exists(FEATURES_PATH):
    print("♻️ Chargement du modèle existant...")
    model = joblib.load(MODEL_PATH)
    trained_features = joblib.load(FEATURES_PATH)
else:
    print("🧠 Entraînement du modèle XGBoost...")
    model = XGBRegressor(n_estimators=200, learning_rate=0.1, max_depth=4)
    model.fit(X, y)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(available_features, FEATURES_PATH)
    trained_features = available_features
    print(f"✅ Modèle sauvegardé : {MODEL_PATH}")
    print(f"✅ Features sauvegardées : {trained_features}")

# ==========================================================
# Étape 3 : Génération des prévisions futures
# ==========================================================
future_dates = pd.date_range(datetime.now().date(), periods=FORECAST_HORIZON).tolist()
forecast_rows = []

# 🔧 Assurer cohérence des features avec celles du modèle
for date in future_dates:
    X_future = X.tail(1).copy()

    # Ajouter les colonnes manquantes avec 0
    for col in trained_features:
        if col not in X_future.columns:
            X_future[col] = 0

    # Supprimer les colonnes en trop
    X_future = X_future[trained_features]

    try:
        y_pred = model.predict(X_future)[0]
    except Exception as e:
        print(f"⚠️ Erreur prédiction ({e}), tentative de réentraînement rapide...")
        model.fit(X, y)
        y_pred = model.predict(X_future)[0]

    forecast_rows.append({
        "date": date,
        "predicted_sales": float(y_pred),
        "forecast_horizon": FORECAST_HORIZON,
        "model_version": "xgb_v1",
    })

# ==========================================================
# Étape 4 : Insertion dans la base
# ==========================================================
db: Session = SessionLocal()
try:
    inserted = 0
    for row in forecast_rows:
        sf = SalesForecast(
            menu_item_id=1,  # Produit par défaut (à adapter)
            date=row["date"],
            predicted_sales=row["predicted_sales"],
            forecast_horizon=row["forecast_horizon"],
            model_version=row["model_version"],
            created_at=datetime.now(),
        )
        db.add(sf)
        db.flush()

        fd = ForecastDetail(
            sales_forecast_id=sf.id,
            menu_item_id=sf.menu_item_id,
            date=sf.date,
            predicted_sales=sf.predicted_sales,
            model_version=sf.model_version,
            forecast_horizon=sf.forecast_horizon,
        )
        db.add(fd)
        inserted += 1

    db.commit()
    print(f"📈 {inserted} prévisions insérées dans sales_forecasts et forecast_details.")
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ✅ Fin du job forecast.")

except Exception as e:
    db.rollback()
    print(f"❌ Erreur lors de l’insertion en base : {e}")
finally:
    db.close()

print("🎯 Fin du script run_forecast.py")
