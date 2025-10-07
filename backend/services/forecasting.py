#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Service : forecasting
------------------------------------------------------------
Génère les prévisions de ventes avec XGBoost à partir du
dataset exporté par `prepare_dataset.py`.

Étapes :
1️⃣ Charger le dataset préparé
2️⃣ Entraîner ou recharger le modèle XGBoost
3️⃣ Générer les prévisions futures (horizon configurable)
4️⃣ Sauvegarder le modèle et insérer les prévisions
   dans les tables SalesForecast et ForecastDetail
============================================================
"""

import os
from datetime import datetime, timedelta
import pandas as pd
import joblib
from xgboost import XGBRegressor
from sqlalchemy import insert
from backend.db import SessionLocal
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_details import ForecastDetail

# === Chemins standards ===
MODEL_DIR = os.path.join("backend", "models", "ml")
MODEL_PATH = os.path.join(MODEL_DIR, "xgb_sales_forecast.pkl")
EXPORT_DIR = os.path.join("backend", "exports")


def forecast_sales(horizon: int = 7, dataset_path: str | None = None):
    """
    Entraîne ou recharge le modèle XGBoost et génère les prévisions de ventes futures.
    Retourne la liste des prévisions : [{date, predicted_qty}, ...]
    """

    forecasts: list[dict] = []

    # =========================================================
    # 🔹 Chargement du dataset
    # =========================================================
    if dataset_path is None:
        today = datetime.now().strftime("%Y-%m-%d")
        dataset_path = os.path.join(EXPORT_DIR, f"dataset_sales_{today}.csv")

    if not os.path.exists(dataset_path):
        print(f"⚠️ Dataset introuvable : {dataset_path}")
        return forecasts

    df = pd.read_csv(dataset_path)
    if df.empty:
        print("⚠️ Dataset vide, aucune prévision générée.")
        return forecasts

    print(f"📊 Dataset chargé ({len(df)} lignes) depuis : {dataset_path}")

    # =========================================================
    # 🔹 Préparation des features
    # =========================================================
    if not {"year", "month", "week", "day_of_week", "is_weekend"}.issubset(df.columns):
        raise ValueError("❌ Le dataset ne contient pas toutes les features nécessaires.")

    X = df[["year", "month", "week", "day_of_week", "is_weekend"]]
    y = df["total_quantity"]

    # =========================================================
    # 🔹 Entraînement du modèle (ou rechargement si existant)
    # =========================================================
    os.makedirs(MODEL_DIR, exist_ok=True)

    if os.path.exists(MODEL_PATH):
        print(f"📦 Rechargement du modèle existant : {MODEL_PATH}")
        model = joblib.load(MODEL_PATH)
    else:
        print("🧠 Entraînement d’un nouveau modèle XGBoost...")
        model = XGBRegressor(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.1,
            subsample=0.9,
            colsample_bytree=0.9,
            random_state=42,
        )
        model.fit(X, y)
        joblib.dump(model, MODEL_PATH)
        print(f"✅ Modèle sauvegardé dans {MODEL_PATH}")

    # =========================================================
    # 🔹 Génération des features futures
    # =========================================================
    last_date = pd.to_datetime(df["sales_date"]).max().date()
    future_dates = [last_date + timedelta(days=i) for i in range(1, horizon + 1)]

    X_future = pd.DataFrame({
        "year": [d.year for d in future_dates],
        "month": [d.month for d in future_dates],
        "week": [d.isocalendar()[1] for d in future_dates],
        "day_of_week": [d.weekday() for d in future_dates],
        "is_weekend": [1 if d.weekday() >= 5 else 0 for d in future_dates],
    })

    y_pred = model.predict(X_future)
    forecasts = [
        {"forecast_date": d, "predicted_qty": round(float(p), 2)}
        for d, p in zip(future_dates, y_pred)
    ]

    print(f"📈 {len(forecasts)} prévisions générées pour {horizon} jours.")

    # =========================================================
    # 🔹 Insertion en base de données
    # =========================================================
    db = SessionLocal()
    try:
        # Création d’un enregistrement agrégé SalesForecast
        forecast_head = SalesForecast(
            date=datetime.utcnow().date(),
            forecast_horizon=horizon,
            predicted_qty=sum(f["predicted_qty"] for f in forecasts),
            model_version="xgb_v1",
        )
        db.add(forecast_head)
        db.flush()  # Récupère forecast_head.id

        # Insertion des détails journaliers
        rows = [
            {
                "forecast_id": forecast_head.id,
                "store_id": None,
                "menu_item_id": None,
                "forecast_date": f["forecast_date"],
                "predicted_qty": f["predicted_qty"],
                "predicted_revenue": None,
                "forecast_horizon": horizon,
                "model_version": "xgb_v1",
                "confidence": None,
            }
            for f in forecasts
        ]

        db.execute(insert(ForecastDetail), rows)
        db.commit()
        print(f"💾 Données insérées dans la base : {len(rows)} lignes ForecastDetail.")
        db.refresh(forecast_head)

    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de l’insertion en base : {e}")
    finally:
        db.close()

    return forecasts


# =========================================================
# 🚀 Exécution directe (test local)
# =========================================================
if __name__ == "__main__":
    preds = forecast_sales(horizon=7)
    print(f"\nPrévisions générées :\n{pd.DataFrame(preds)}")
