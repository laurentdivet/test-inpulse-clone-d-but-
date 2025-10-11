#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================
🧠 Dashboard principal — Inpulse-AI Clone (robuste)
-------------------------------------------------------------
Application Dash centralisant :
  1️⃣ Prévisions de ventes
  2️⃣ Performances (MAE / RMSE / MAPE)
  3️⃣ Précision du modèle
  4️⃣ Historique des runs du pipeline

Usage :
    PYTHONPATH=. python3 backend/dashboard/dashboard_main.py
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
# 🛟 Utilitaires d’affichage
# ============================================================
def _warn(msg: str) -> html.Div:
    return html.Div(
        msg,
        style={
            "background": "#fff3cd",
            "border": "1px solid #ffeeba",
            "color": "#856404",
            "padding": "12px",
            "borderRadius": "8px",
            "fontWeight": 600,
        },
    )

# ============================================================
# 📥 Chargement des données utilitaires
# ============================================================
def load_sql(view_name: str) -> pd.DataFrame:
    """
    Charge une vue SQL en DataFrame avec gestion d’erreurs.
    Retourne un DataFrame (potentiellement vide) au lieu de lever.
    """
    try:
        query = f"SELECT * FROM {view_name}"
        df = pd.read_sql(query, engine)
        df.columns = [c.lower() for c in df.columns]
        if df.empty:
            print(f"⚠️ Vue '{view_name}' vide — aucun enregistrement trouvé.")
        return df
    except Exception as e:
        print(f"💥 Erreur lors du chargement de la vue '{view_name}': {e}")
        return pd.DataFrame()

# ============================================================
# 🔹 Fonctions de visualisation (avec garde-fous)
# ============================================================
def view_forecast():
    df = load_sql("dashboard_forecast")
    if df.empty:
        return _warn("⚠️ Aucune donnée disponible pour les prévisions (dashboard_forecast).")

    # Conversions sûres
    if "forecast_date" in df:
        df["forecast_date"] = pd.to_datetime(df["forecast_date"], errors="coerce")
        df = df.dropna(subset=["forecast_date"])
    if "predicted_sales_total" in df:
        df["predicted_sales_total"] = pd.to_numeric(df["predicted_sales_total"], errors="coerce")

    if df.empty:
        return _warn("⚠️ Données de prévision invalides après conversion.")

    fig = px.line(
        df.sort_values("forecast_date"),
        x="forecast_date",
        y="predicted_sales_total",
        color="menu_item_id",
        title="📈 Prévisions de ventes par produit",
        labels={"forecast_date": "Date", "predicted_sales_total": "Ventes prévues"},
        markers=True,
    )
    fig.update_layout(template="plotly_white")
    return html.Div([
        html.H3("📊 Prévisions globales (Forecast)"),
        dcc.Graph(figure=fig)
    ])


def view_metrics():
    df = load_sql("dashboard_forecast_metrics")
    if df.empty:
        return _warn("⚠️ Aucune donnée disponible pour les métriques (dashboard_forecast_metrics).")

    # Conversions sûres
    if "forecast_date" in df:
        df["forecast_date"] = pd.to_datetime(df["forecast_date"], errors="coerce")
        df = df.dropna(subset=["forecast_date"])

    for c in ["mae", "rmse", "mape"]:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    if df.empty or not {"mae", "rmse", "mape"}.issubset(df.columns):
        return _warn("⚠️ Colonnes de métriques manquantes ou non numériques.")

    # Évite l’erreur Plotly “wide-form types”
    df_daily = (
        df.groupby("forecast_date")[["mae", "rmse", "mape"]]
        .mean()
        .reset_index()
        .sort_values("forecast_date")
    )
    for c in ["mae", "rmse", "mape"]:
        df_daily[c] = pd.to_numeric(df_daily[c], errors="coerce")

    if df_daily[["mae", "rmse", "mape"]].dropna(how="all").empty:
        return _warn("⚠️ Pas de valeurs numériques exploitables pour tracer les métriques.")

    fig = px.line(
        df_daily,
        x="forecast_date",
        y=["mae", "rmse", "mape"],
        title="📉 Évolution des métriques de performance",
        markers=True,
    )
    fig.update_layout(template="plotly_white", legend_title_text="")
    return html.Div([
        html.H3("📈 Performances du modèle"),
        dcc.Graph(figure=fig)
    ])


def view_accuracy():
    df = load_sql("dashboard_forecast_accuracy_overview")
    if df.empty:
        return _warn("⚠️ Aucune donnée disponible pour l’accuracy (dashboard_forecast_accuracy_overview).")

    if "forecast_date" in df:
        df["forecast_date"] = pd.to_datetime(df["forecast_date"], errors="coerce")
        df = df.dropna(subset=["forecast_date"])

    for c in ["mae", "rmse", "mape"]:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    if df.empty or "mape" not in df:
        return _warn("⚠️ Impossible d’afficher l’accuracy (colonnes manquantes).")

    fig = px.density_heatmap(
        df,
        x="forecast_date",
        y="menu_item_id",
        z="mape",
        title="🔥 Heatmap de la précision du modèle (MAPE)",
        color_continuous_scale="RdYlGn_r",
    )
    fig.update_layout(template="plotly_white")
    return html.Div([
        html.H3("🎯 Précision du modèle (Accuracy Overview)"),
        dcc.Graph(figure=fig)
    ])


def view_pipeline_runs():
    df = load_sql("dashboard_pipeline_runs")
    if df.empty:
        return _warn("⚠️ Aucune donnée d’exécution de pipeline (dashboard_pipeline_runs).")

    # Conversions & garde-fous pour timeline
    if "started_at" in df:
        df["started_at"] = pd.to_datetime(df["started_at"], errors="coerce")
    if "ended_at" in df:
        df["ended_at"] = pd.to_datetime(df["ended_at"], errors="coerce")

    # Remplace ended_at manquants par started_at (évite crash de px.timeline)
    if "ended_at" in df and "started_at" in df:
        df["ended_at"] = df["ended_at"].fillna(df["started_at"])

    # Id en str pour affichage plus propre
    if "id" in df:
        df["id"] = df["id"].astype(str)

    needed = {"started_at", "ended_at", "id", "status"}
    if not needed.issubset(df.columns):
        return _warn("⚠️ Colonnes insuffisantes pour tracer la timeline des runs.")

    df = df.dropna(subset=["started_at", "ended_at"])
    if df.empty:
        return _warn("⚠️ Aucune ligne exploitable pour la timeline (dates manquantes).")

    fig = px.timeline(
        df.sort_values("started_at"),
        x_start="started_at",
        x_end="ended_at",
        y="id",
        color="status",
        title="⚙️ Historique des exécutions du pipeline",
        labels={"id": "PipelineRun ID"},
    )
    fig.update_layout(template="plotly_white", xaxis_title="Date", yaxis_title="Run ID")
    return html.Div([
        html.H3("🧱 Historique des exécutions pipeline"),
        dcc.Graph(figure=fig)
    ])

# ============================================================
# 🧭 App multi-onglets
# ============================================================
app = dash.Dash(__name__, suppress_callback_exceptions=True)
app.title = "Inpulse-AI Dashboard Global"

app.layout = html.Div([
    html.H1("🧠 Inpulse-AI Clone — Tableau de bord global", style={"textAlign": "center"}),
    dcc.Tabs(
        id="tabs",
        value="forecast",
        children=[
            dcc.Tab(label="Prévisions", value="forecast"),
            dcc.Tab(label="Performances", value="metrics"),
            dcc.Tab(label="Précision", value="accuracy"),
            dcc.Tab(label="Pipeline Runs", value="runs"),
        ],
        colors={
            "border": "white",
            "primary": "#007bff",
            "background": "#f8f9fa"
        }
    ),
    html.Div(id="tabs-content", style={"margin": "30px"})
])


@app.callback(
    dash.Output("tabs-content", "children"),
    [dash.Input("tabs", "value")]
)
def render_tab(tab):
    print(f"🧭 Onglet sélectionné : {tab}")
    if tab == "forecast":
        return view_forecast()
    elif tab == "metrics":
        return view_metrics()
    elif tab == "accuracy":
        return view_accuracy()
    elif tab == "runs":
        return view_pipeline_runs()
    else:
        return _warn("⚠️ Onglet inconnu.")

# ============================================================
# 🚀 Lancement
# ============================================================
if __name__ == "__main__":
    print("✅ Dashboard global lancé sur http://127.0.0.1:8050")
    app.run_server(debug=True, port=8050)
