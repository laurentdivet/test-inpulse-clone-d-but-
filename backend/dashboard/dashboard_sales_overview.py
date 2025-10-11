#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================
📊 Dashboard — Vue globale des ventes (réelles vs prévisions)
-------------------------------------------------------------
Affiche les ventes prévues et réelles jour par jour,
ainsi que les métriques globales d’erreur (MAE, RMSE, MAPE).

Usage :
    PYTHONPATH=. python3 backend/dashboard/dashboard_sales_overview.py
=============================================================
"""

import os
import pandas as pd
import dash
from dash import dcc, html
import plotly.express as px
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from dotenv import load_dotenv

# ============================================================
# ⚙️ Configuration et connexion DB
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
ENV_PATH = os.path.join(BACKEND_DIR, ".env")
if not os.path.exists(ENV_PATH):
    ENV_PATH = os.path.abspath(os.path.join(BACKEND_DIR, "..", ".env"))

load_dotenv(ENV_PATH)

DB_USER = os.getenv("DB_USER", "inpulse")
DB_PASS = quote_plus(os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!"))
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

ENGINE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(ENGINE_URL)

# ============================================================
# 📥 Chargement des données
# ============================================================
def load_sales_overview():
    query = "SELECT * FROM dashboard_sales_overview_src"
    df = pd.read_sql(query, engine)
    df.columns = [c.lower() for c in df.columns]
    df["date"] = pd.to_datetime(df["date"])
    return df

# ============================================================
# 📊 Visualisations
# ============================================================
def build_sales_vs_forecast(df):
    """Graphique : ventes réelles vs prédites"""
    df_sorted = df.sort_values("date")
    fig = px.line(
        df_sorted,
        x="date",
        y=["total_predicted_sales", "total_actual_sales"],
        title="📈 Ventes prévues vs réelles",
        labels={"value": "Quantité", "date": "Date"},
        markers=True,
    )
    fig.update_layout(template="plotly_white", legend_title_text="")
    return fig


def build_error_metrics(df):
    """Graphique : évolution des erreurs MAE / RMSE / MAPE"""
    df_sorted = df.sort_values("date")
    fig = px.line(
        df_sorted,
        x="date",
        y=["mae", "rmse", "mape"],
        title="📉 Évolution des erreurs de prévision",
        markers=True,
    )
    fig.update_layout(template="plotly_white", legend_title_text="")
    return fig

# ============================================================
# 🚀 Application Dash
# ============================================================
app = dash.Dash(__name__)
app.title = "Dashboard — Ventes globales"

df = load_sales_overview()

app.layout = html.Div([
    html.H1("📊 Vue globale des ventes — Inpulse-AI Clone", style={"textAlign": "center"}),

    html.Div([
        html.H3("📈 Ventes prévues vs réelles"),
        dcc.Graph(figure=build_sales_vs_forecast(df)),
    ], style={"margin": "40px"}),

    html.Div([
        html.H3("📉 Indicateurs d'erreur (MAE, RMSE, MAPE)"),
        dcc.Graph(figure=build_error_metrics(df)),
    ], style={"margin": "40px"}),
])

# ============================================================
# ▶️ Lancement
# ============================================================
if __name__ == "__main__":
    print("✅ Dashboard lancé sur http://127.0.0.1:8060")
    app.run_server(debug=True, port=8060)
