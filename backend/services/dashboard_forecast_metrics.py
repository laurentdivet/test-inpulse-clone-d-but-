#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Dashboard Forecast Metrics (D-lice-Go v1.0)
------------------------------------------------------------
Affiche les performances IA :
 - MAPE (%)
 - Biais
 - R²
 - Corrélation température/ventes
============================================================
"""

import pandas as pd
from dash import Dash, html, dcc
import plotly.express as px
from sqlalchemy import create_engine
import os

# 🔧 Configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://inpulse:SuperMotDePasseAI2025!@127.0.0.1:3306/inpulse"
)
engine = create_engine(DATABASE_URL)

# ============================================================
# 📊 Chargement des données
# ============================================================
def load_metrics():
    query = """
    SELECT
        DATE(timestamp) AS date,
        model_name,
        ROUND(AVG(mape)*100, 2) AS mape_pct,
        ROUND(AVG(bias), 3) AS bias,
        ROUND(AVG(r2), 3) AS r2,
        ROUND(AVG(corr_weather_sales), 3) AS corr_weather_sales
    FROM forecast_metrics
    GROUP BY DATE(timestamp), model_name
    ORDER BY DATE(timestamp) DESC
    LIMIT 30;
    """
    return pd.read_sql(query, engine)


# ============================================================
# 🖥️ Dashboard
# ============================================================
def create_dashboard():
    df = load_metrics()

    app = Dash(__name__)
    app.title = "Performance IA – D-lice-Go"

    # Graphique MAPE
    fig_mape = px.line(
        df,
        x="date",
        y="mape_pct",
        title="📉 MAPE (%) – Erreur Moyenne du Modèle",
        markers=True,
        color="model_name"
    )

    # Graphique Biais
    fig_bias = px.bar(
        df,
        x="date",
        y="bias",
        title="⚖️ Biais du Modèle (Prévu - Réel)",
        color="model_name"
    )

    # Graphique R²
    fig_r2 = px.line(
        df,
        x="date",
        y="r2",
        title="📈 Coefficient de Détermination (R²)",
        markers=True,
        color="model_name"
    )

    # Graphique Corrélation météo / ventes
    fig_corr = px.area(
        df,
        x="date",
        y="corr_weather_sales",
        title="🌤️ Corrélation Température / Ventes",
        color="model_name"
    )

    # Mise en page
    app.layout = html.Div([
        html.H1("🚀 Performance du moteur IA – D-lice-Go", style={"textAlign": "center"}),
        dcc.Graph(figure=fig_mape),
        dcc.Graph(figure=fig_bias),
        dcc.Graph(figure=fig_r2),
        dcc.Graph(figure=fig_corr),
        html.Footer("© 2025 D-lice-Go | IA Forecast Engine", style={"textAlign": "center", "marginTop": "40px"})
    ])

    return app


if __name__ == "__main__":
    app = create_dashboard()
    app.run_server(host="0.0.0.0", port=8052, debug=False)
