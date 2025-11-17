#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Évaluation du modèle de prévision (D-lice-Go v1.0)
------------------------------------------------------------
Calcule et enregistre les métriques :
 - MAPE (Mean Absolute Percentage Error)
 - Biais moyen (Forecast - Actual)
 - R² (coefficient de détermination)
 - Corrélation température / ventes
============================================================
"""

import pandas as pd
from sklearn.metrics import mean_absolute_percentage_error, r2_score
from sqlalchemy import create_engine
from datetime import datetime
import numpy as np
import os

# 🔧 Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://inpulse:SuperMotDePasseAI2025!@127.0.0.1:3306/inpulse")
engine = create_engine(DATABASE_URL)

def evaluate_model(y_true, y_pred, weather_df=None):
    """Calcule les métriques de performance du modèle"""
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    mape = mean_absolute_percentage_error(y_true, y_pred)
    bias = float(np.mean(y_pred - y_true))
    r2 = r2_score(y_true, y_pred)
    corr = float(weather_df["temperature"].corr(weather_df["sales"])) if weather_df is not None else None
    return {"mape": mape, "bias": bias, "r2": r2, "corr_weather_sales": corr}

def save_metrics(metrics: dict, model_name="xgboost_forecast"):
    """Enregistre les résultats dans la table SQL forecast_metrics"""
    df = pd.DataFrame([{
        "timestamp": datetime.utcnow(),
        "model_name": model_name,
        **metrics
    }])
    df.to_sql("forecast_metrics", con=engine, if_exists="append", index=False)
    print("✅ Métriques enregistrées :", metrics)

if __name__ == "__main__":
    # Exemple fictif pour test local
    actual = [100, 120, 150, 130]
    predicted = [110, 115, 160, 125]
    weather_df = pd.DataFrame({"temperature": [25, 28, 26, 24], "sales": actual})
    metrics = evaluate_model(actual, predicted, weather_df)
    save_metrics(metrics)
