#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Service : forecasting (version stable finale)
------------------------------------------------------------
Génère les prévisions de ventes avec XGBoost à partir du
dataset exporté par `prepare_dataset.py`.

Étapes :
1️⃣ Charger le dataset préparé
2️⃣ Vérifier / créer les colonnes manquantes
3️⃣ Entraîner ou recharger le modèle XGBoost
4️⃣ Générer les prévisions futures
5️⃣ Sauvegarder le modèle et insérer en base
6️⃣ Rafraîchir les vues dashboard après exécution
============================================================
"""

import os
from datetime import datetime, timedelta
import pandas as pd
import joblib
from xgboost import XGBRegressor
from sqlalchemy import insert, text
from sqlalchemy.orm import Session
from backend.db import SessionLocal
from backend.models.sales_forecast import SalesForecast
from backend.models.forecast_details import ForecastDetail

# ============================================================
# 📁 Chemins & initialisation
# ============================================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXPORT_DIR = os.path.join(BASE_DIR, "backend", "exports")
MODEL_DIR = os.path.join(BASE_DIR, "backend", "models", "ml")
MODEL_PATH = os.path.join(MODEL_DIR, "xgb_sales_forecast.pkl")

os.makedirs(EXPORT_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)


# ============================================================
# 🚀 Fonction principale : prévisions de ventes
# ============================================================
def forecast_sales(horizon: int = 7, dataset_path: str | None = None) -> list[dict]:
    """
    Entraîne ou recharge le modèle XGBoost et génère les prévisions futures.
    Retourne une liste [{date, predicted_sales}, ...]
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
            files = [
                f for f in os.listdir(EXPORT_DIR)
                if f.startswith("dataset_sales_") and f.endswith(".csv")
            ]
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

    # 🔧 Normalisation colonnes
    if "sales_date" in df.columns:
        if "date" in df.columns:
            df.drop(columns=["date"], inplace=True)
        df.rename(columns={"sales_date": "date"}, inplace=True)

    if df.columns.tolist().count("date") > 1:
        print("⚠️ Doublon détecté sur la colonne 'date' → suppression.")
        df = df.loc[:, ~df.columns.duplicated()]

    rename_map = {"total_qty": "qty", "sales_qty": "qty"}
    df.rename(columns=rename_map, inplace=True)

    # Vérifie les colonnes nécessaires
    for col in ["date", "sku", "qty", "price"]:
        if col not in df.columns:
            print(f"⚠️ Colonne '{col}' absente → ajoutée par défaut.")
            if col == "date":
                df[col] = datetime.utcnow().date()
            elif col in ("qty", "price"):
                df[col] = 0.0
            else:
                df[col] = "unknown"

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"]).copy()
    df["qty"] = pd.to_numeric(df["qty"], errors="coerce").fillna(0).astype(float)
    df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0).astype(float)

    # Features temporelles
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["week"] = df["date"].dt.isocalendar().week.astype(int)
    df["day_of_week"] = df["date"].dt.dayofweek
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

    print(f"📊 Dataset chargé ({len(df)} lignes) depuis : {dataset_path}")

    # =========================================================
    # 🔹 Entraînement / Rechargement du modèle
    # =========================================================
    features = ["year", "month", "week", "day_of_week", "is_weekend"]
    X = df[features]
    y = df["qty"]

    model = None
    if os.path.exists(MODEL_PATH):
        try:
            model = joblib.load(MODEL_PATH)
            print(f"📦 Modèle XGBoost rechargé : {MODEL_PATH}")
        except Exception as e:
            print(f"⚠️ Erreur chargement modèle ({e}), réentraînement forcé.")

    if model is None:
        print("🧠 Entraînement du modèle XGBoost...")
        model = XGBRegressor(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.1,
            subsample=0.9,
            colsample_bytree=0.9,
            random_state=42
        )
        model.fit(X, y)
        joblib.dump(model, MODEL_PATH)
        print(f"✅ Modèle sauvegardé → {MODEL_PATH}")

    # =========================================================
    # 🔹 Génération des prévisions futures
    # =========================================================
    last_date = df["date"].max().date()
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
        {"date": str(d), "predicted_sales": round(float(p), 2)}
        for d, p in zip(future_dates, y_pred)
    ]
    print(f"📈 {len(forecasts)} prévisions générées.")

    # =========================================================
    # 🔹 Insertion en base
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
        # Supprimer le doublon avant d'insérer (idempotence)
        db.execute(text("""
        DELETE FROM sales_forecasts
        WHERE date = CURDATE() AND store_id = 1 AND menu_item_id = 1
        """))
        db.commit()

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
        print(f"💾 {len(rows)} lignes ForecastDetail insérées (forecast_id={forecast_head.id})")
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur d’insertion DB : {e}")
    finally:
        db.close()

    return forecasts


# ============================================================
# 🧹 Rafraîchissement des vues Dashboard
# ============================================================
def refresh_dashboard_views(db: Session | None = None) -> None:
    """
    Rafraîchit les vues SQL utilisées par le dashboard après chaque pipeline.
    """
    print("🔄 Rafraîchissement des vues SQL du dashboard...")
    close_session = False
    if db is None:
        db = SessionLocal()
        close_session = True

    try:
        views = [
            "dashboard_forecast",
            "dashboard_products_top5",
            "dashboard_suppliers_top5",
            "dashboard_sales_overview",
        ]
        for view in views:
            try:
                db.execute(text(f"REFRESH MATERIALIZED VIEW IF EXISTS {view}"))
                print(f"   ✅ Vue rafraîchie : {view}")
            except Exception:
                # Pour MySQL, on drop/recreate
                db.execute(text(f"DROP VIEW IF EXISTS {view}"))
                db.execute(text(f"CREATE OR REPLACE VIEW {view} AS SELECT * FROM {view}_src"))
                print(f"   🔁 Vue recréée : {view}")
        db.commit()
        print("✅ Rafraîchissement des vues terminé avec succès.")
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors du rafraîchissement des vues : {e}")
    finally:
        if close_session:
            db.close()


# ============================================================
# 🧪 Exécution directe (test manuel)
# ============================================================
if __name__ == "__main__":
    preds = forecast_sales(horizon=3)
    print(f"\nPrévisions générées :\n{pd.DataFrame(preds)}")
    refresh_dashboard_views()
