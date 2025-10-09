#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Service : forecasting
------------------------------------------------------------
Génère les prévisions de ventes avec XGBoost à partir du
dataset exporté par `prepare_data.py`.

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

# ============================================================
# 🚀 Fonction principale
# ============================================================
def forecast_sales(horizon: int = 7, dataset_path: str | None = None):
    """
    Entraîne ou recharge le modèle XGBoost et génère les prévisions futures.
    Retourne la liste [{date, predicted_sales}, ...]
    """
    forecasts: list[dict] = []

    # =========================================================
    # 🔹 Chargement du dataset
    # =========================================================
    if dataset_path is None:
        latest = os.path.join(EXPORT_DIR, "dataset_sales_latest.csv")
        if os.path.exists(latest):
            dataset_path = latest
        else:
            files = [f for f in os.listdir(EXPORT_DIR) if f.startswith("dataset_sales_") and f.endswith(".csv")]
            if not files:
                print("⚠️ Aucun dataset trouvé.")
                return forecasts
            files.sort()
            dataset_path = os.path.join(EXPORT_DIR, files[-1])

    if not os.path.exists(dataset_path):
        print(f"⚠️ Dataset introuvable : {dataset_path}")
        return forecasts

    df = pd.read_csv(dataset_path)
    if df.empty:
        print("⚠️ Dataset vide, aucune prévision générée.")
        return forecasts

    df.columns = [c.lower().strip() for c in df.columns]
    df.rename(columns={"sales_date": "date", "total_qty": "qty"}, inplace=True)
    print(f"📊 Dataset chargé ({len(df)} lignes) depuis : {dataset_path}")

    if "qty" not in df.columns:
        raise KeyError("❌ Colonne 'qty' manquante dans le dataset.")
    if not {"year", "month", "week", "day_of_week", "is_weekend"}.issubset(df.columns):
        raise ValueError("❌ Le dataset ne contient pas toutes les features nécessaires.")

    X = df[["year", "month", "week", "day_of_week", "is_weekend"]]
    y = df["qty"]

    # =========================================================
    # 🔹 Entraînement / Rechargement du modèle
    # =========================================================
    os.makedirs(MODEL_DIR, exist_ok=True)
    if os.path.exists(MODEL_PATH):
        try:
            model = joblib.load(MODEL_PATH)
            print(f"📦 Modèle XGBoost rechargé : {MODEL_PATH}")
        except Exception:
            print("⚠️ Erreur de chargement du modèle, réentraînement forcé...")
            model = XGBRegressor(
                n_estimators=200, max_depth=5, learning_rate=0.1,
                subsample=0.9, colsample_bytree=0.9, random_state=42
            )
            model.fit(X, y)
            joblib.dump(model, MODEL_PATH)
    else:
        print("🧠 Entraînement initial du modèle XGBoost...")
        model = XGBRegressor(
            n_estimators=200, max_depth=5, learning_rate=0.1,
            subsample=0.9, colsample_bytree=0.9, random_state=42
        )
        model.fit(X, y)
        joblib.dump(model, MODEL_PATH)
        print(f"✅ Modèle sauvegardé dans {MODEL_PATH}")

    # =========================================================
    # 🔹 Génération des features futures
    # =========================================================
    last_date = pd.to_datetime(df["date"]).max().date()
    future_dates = [last_date + timedelta(days=i) for i in range(1, horizon + 1)]
    X_future = pd.DataFrame({
        "year": [d.year for d in future_dates],
        "month": [d.month for d in future_dates],
        "week": [d.isocalendar()[1] for d in future_dates],
        "day_of_week": [d.weekday() for d in future_dates],
        "is_weekend": [1 if d.weekday() >= 5 else 0 for d in future_dates],
    })

    y_pred = model.predict(X_future)
    forecasts = [{"date": str(d), "predicted_sales": round(float(p), 2)} for d, p in zip(future_dates, y_pred)]

    print(f"📈 {len(forecasts)} prévisions générées.")

    # =========================================================
    # 🔹 Insertion DB avec valeurs par défaut
    # =========================================================
    db = SessionLocal()
    try:
        forecast_head = SalesForecast(
            date=datetime.utcnow().date(),
            forecast_horizon=horizon,
            predicted_qty=sum(f["predicted_sales"] for f in forecasts),
            model_version="xgb_v1",
            store_id=1,
            menu_item_id=1,
        )
        db.add(forecast_head)
        db.flush()

        rows = [
            {
                "forecast_id": forecast_head.id,
                "forecast_date": f["date"],
                "predicted_qty": f["predicted_sales"],
                "forecast_horizon": horizon,
                "model_version": "xgb_v1",
                "store_id": 1,
                "menu_item_id": 1,
            }
            for f in forecasts
        ]
        db.execute(insert(ForecastDetail), rows)
        db.commit()
        print(f"💾 {len(rows)} lignes ForecastDetail insérées (id={forecast_head.id})")
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur d’insertion en base : {e}")
    finally:
        db.close()

    return forecasts


if __name__ == "__main__":
    preds = forecast_sales(horizon=3)
    print(f"\nPrévisions générées :\n{pd.DataFrame(preds)}")
