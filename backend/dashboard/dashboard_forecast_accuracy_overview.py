#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================
📊 Dashboard : dashboard_forecast_accuracy_overview.py
-------------------------------------------------------------
Affiche les indicateurs d’erreur du modèle de prévision
(MAE, RMSE, MAPE) à partir de la vue SQL :
`dashboard_forecast_accuracy_overview`.

Composants :
 - Cartes KPI globales (MAE / RMSE / MAPE)
 - Évolution temporelle des erreurs
 - Heatmap de la précision par produit / date
 - Classement des modèles

Usage :
    PYTHONPATH=. python3 backend/dashboard/dashboard_forecast_accuracy_overview.py
=============================================================
"""

import os
import pandas as pd
import plotly.express as px
import dash
from dash import dcc, html
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from dotenv import load_dotenv

# ============================================================
# ⚙️ Configuration & Connexion
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
ENV_PATH = os.path.join(BACKEND_DIR, ".env")
if not os.path.exists(ENV_PATH):
    ENV_PATH = os.path.abspath(os.path.join(BACKEND_DIR, "..", ".env"))

load_dotenv(ENV_PATH)

DB_USER = os.getenv("DB_USER", "inpulse")
DB_PASS = quote_plus(os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!"))
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

ENGINE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(ENGINE_URL)

# ============================================================
# 📥 Chargement des données
# ============================================================
def load_accuracy_data():
    query = "SELECT * FROM dashboard_forecast_accuracy_overview"
    df = pd.read_sql(query, engine)
    if df.empty:
        raise ValueError("⚠️ Aucune donnée trouvée dans la vue dashboard_forecast_accuracy_overview.")
    df["forecast_date"] = pd.to_datetime(df["forecast_date"])
    return df

df = load_accuracy_data()

# ============================================================
# 📊 Fonctions de visualisation
# ============================================================
def kpi_card(title, value, color):
    return html.Div(
        [
            html.H4(title, style={"color": "#555", "fontWeight": "bold", "marginBottom": "4px"}),
            html.H2(f"{value:.2f}", style={"color": color, "marginTop": "0px"}),
        ],
        style={
            "background": "#f8f9fa",
            "borderRadius": "12px",
            "padding": "15px",
            "boxShadow": "0 2px 6px rgba(0,0,0,0.1)",
            "textAlign": "center",
            "width": "200px",
            "display": "inline-block",
            "margin": "8px",
        },
    )


def build_error_evolution(df):
    df_daily = (
        df.groupby("forecast_date")[["mae", "rmse", "mape"]]
        .mean()
        .reset_index()
        .sort_values("forecast_date")
    )

    # 🩹 Correction : forcer les colonnes à être numériques
    for col in ["mae", "rmse", "mape"]:
        df_daily[col] = pd.to_numeric(df_daily[col], errors="coerce")

    fig = px.line(
        df_daily,
        x="forecast_date",
        y=["mae", "rmse", "mape"],
        title="📈 Évolution des erreurs globales (MAE, RMSE, MAPE)",
        labels={"value": "Erreur", "variable": "Métrique"},
        markers=True,
    )
    fig.update_layout(template="plotly_white", legend_title_text="")
    return fig


def build_heatmap(df):
    df_heat = (
        df.groupby(["menu_item_id", "forecast_date"])["mape"]
        .mean()
        .reset_index()
    )
    fig = px.density_heatmap(
        df_heat,
        x="forecast_date",
        y="menu_item_id",
        z="mape",
        color_continuous_scale="RdYlGn_r",
        title="🔥 Heatmap de la précision (MAPE) par produit et date",
        labels={"forecast_date": "Date", "menu_item_id": "Produit", "mape": "MAPE (%)"},
    )
    fig.update_layout(template="plotly_white")
    return fig


def build_model_ranking(df):
    df_rank = (
        df.groupby("model_version")[["mae", "rmse", "mape"]]
        .mean()
        .reset_index()
        .sort_values("mae")
    )
    fig = px.bar(
        df_rank,
        x="model_version",
        y="mae",
        color="rmse",
        title="🏆 Classement des modèles par performance (MAE vs RMSE)",
        labels={"mae": "Erreur absolue moyenne", "rmse": "Erreur quadratique moyenne"},
        text_auto=".2f",
    )
    fig.update_layout(template="plotly_white")
    return fig


# ============================================================
# 🖥️ App Dash
# ============================================================
app = dash.Dash(__name__)
app.title = "Dashboard Forecast Accuracy Overview"

avg_mae = df["mae"].mean()
avg_rmse = df["rmse"].mean()
avg_mape = df["mape"].mean()

app.layout = html.Div(
    [
        html.H1("📊 Suivi des performances du modèle de prévision", style={"textAlign": "center"}),
        html.Div(
            [
                kpi_card("MAE moyen", avg_mae, "#007bff"),
                kpi_card("RMSE moyen", avg_rmse, "#17a2b8"),
                kpi_card("MAPE moyen (%)", avg_mape, "#28a745"),
            ],
            style={"textAlign": "center"},
        ),
        html.Br(),
        dcc.Graph(figure=build_error_evolution(df)),
        html.Br(),
        dcc.Graph(figure=build_heatmap(df)),
        html.Br(),
        dcc.Graph(figure=build_model_ranking(df)),
    ],
    style={"margin": "30px"},
)

# ============================================================
# 🚀 Lancement
# ============================================================
if __name__ == "__main__":
    print("✅ Dashboard Forecast Accuracy Overview lancé sur http://127.0.0.1:8053")
    app.run_server(debug=True, port=8053)
