from datetime import datetime, timedelta
import os
import pandas as pd
import joblib
from xgboost import XGBRegressor
from sqlalchemy import text
from db import SessionLocal


MODEL_PATH = "models/sales_forecast_model.pkl"


def forecast_sales(horizon: int = 7, dataset_path: str = None):
    """
    Fonction de prévision des ventes.
    - Charge le dataset préparé
    - Entraîne un modèle XGBoost
    - Retourne et insère une liste de dicts :
      [{ "date": "YYYY-MM-DD", "predicted_sales": float }, ...]
    """

    forecasts = []

    # === Charger le dataset ===
    if dataset_path is None:
        today = datetime.now().strftime("%Y-%m-%d")
        dataset_path = f"exports/dataset_sales_{today}.csv"

    if not os.path.exists(dataset_path):
        print(f"⚠️ Dataset introuvable : {dataset_path}")
        return forecasts

    df = pd.read_csv(dataset_path)
    if df.empty:
        print("⚠️ Dataset vide, pas de prévisions générées.")
        return forecasts

    print(f"📊 Dataset chargé : {len(df)} lignes")

    # === Features + target ===
    X = df[["year", "month", "week", "day_of_week", "is_weekend"]]
    y = df["total_quantity"]

    # === Entraînement du modèle ===
    model = XGBRegressor(n_estimators=100, max_depth=4, learning_rate=0.1)
    model.fit(X, y)

    os.makedirs("models", exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"✅ Modèle sauvegardé : {MODEL_PATH}")

    # === Générer les dates futures ===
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

    # === Construire la liste des prévisions ===
    for d, p in zip(future_dates, y_pred):
        forecasts.append({
            "date": d.isoformat(),
            "predicted_sales": float(p)
        })

    # === Insérer en base ===
    db = SessionLocal()
    try:
        db.execute(text("DELETE FROM sales_forecasts"))  # purge ancienne prévision
        for f in forecasts:
            db.execute(
                text("INSERT INTO sales_forecasts (date, predicted_sales) VALUES (:d, :p)"),
                {"d": f["date"], "p": f["predicted_sales"]}
            )
        db.commit()
        print(f"📈 {len(forecasts)} prévisions insérées dans sales_forecasts.")
    finally:
        db.close()

    return forecasts
