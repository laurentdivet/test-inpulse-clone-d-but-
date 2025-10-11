#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================
💻 Dashboard Global — Inpulse-AI Clone (Délice’Go Edition)
-------------------------------------------------------------
Version avec barre latérale interactive :
  🧭 Navigation fluide entre les onglets
  🖼️ Logo + Branding Délice’Go
  💅 Style moderne inspiré d’Inpulse.ai
=============================================================
"""

import os
import pandas as pd
import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from dotenv import load_dotenv

# ============================================================
# ⚙️ Connexion MySQL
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
# 📊 Fonctions de chargement
# ============================================================
def load_view(view_name: str) -> pd.DataFrame:
    """Charge une vue SQL et retourne un DataFrame normalisé."""
    try:
        df = pd.read_sql(f"SELECT * FROM {view_name}", engine)
        df.columns = [c.lower() for c in df.columns]
        return df
    except Exception as e:
        print(f"⚠️ Erreur de chargement {view_name}: {e}")
        return pd.DataFrame()

# ============================================================
# 📈 Fonctions graphiques
# ============================================================
def graph_forecast():
    df = load_view("dashboard_forecast")
    if df.empty:
        return html.Div("⚠️ Aucune donnée de prévision disponible.", style={"color": "red"})
    if "total_predicted_qty" in df.columns:
        df.rename(columns={"total_predicted_qty": "predicted_sales_total"}, inplace=True)
    fig = px.line(
        df,
        x="forecast_date",
        y="predicted_sales_total",
        color="menu_item_id",
        title="📈 Prévisions de ventes"
    )
    fig.update_layout(template="plotly_white")
    return dcc.Graph(figure=fig)


def graph_metrics():
    df = load_view("dashboard_forecast_metrics")
    if df.empty:
        return html.Div("⚠️ Pas de métriques disponibles.")
    fig = px.line(
        df,
        x="forecast_date",
        y=["mae", "rmse", "mape"],
        title="📉 Évolution des erreurs (MAE / RMSE / MAPE)",
        markers=True
    )
    fig.update_layout(template="plotly_white")
    return dcc.Graph(figure=fig)


def graph_accuracy():
    df = load_view("dashboard_forecast_accuracy_overview")
    if df.empty:
        return html.Div("⚠️ Pas de données de précision disponibles.")
    fig = px.density_heatmap(
        df,
        x="forecast_date",
        y="menu_item_id",
        z="mape",
        title="🎯 Heatmap de précision du modèle (MAPE)",
        color_continuous_scale="RdYlGn_r"
    )
    fig.update_layout(template="plotly_white")
    return dcc.Graph(figure=fig)


def graph_sales():
    df = load_view("dashboard_sales_overview_src")
    if df.empty:
        return html.Div("⚠️ Pas de données de ventes.")
    ycols = [c for c in df.columns if "sales" in c]
    fig = px.line(
        df,
        x="date",
        y=ycols,
        title="💶 Ventes prévues vs réelles",
        markers=True
    )
    fig.update_layout(template="plotly_white")
    return dcc.Graph(figure=fig)


def graph_pipeline():
    df = load_view("dashboard_pipeline_runs_src")
    if df.empty:
        return html.Div("⚙️ Aucune exécution pipeline enregistrée.")
    if "started_at" in df.columns:
        df["started_at"] = pd.to_datetime(df["started_at"], errors="coerce")
    if "ended_at" in df.columns:
        df["ended_at"] = pd.to_datetime(df["ended_at"], errors="coerce")
    fig = px.timeline(
        df,
        x_start="started_at",
        x_end="ended_at",
        y="run_type" if "run_type" in df.columns else "id",
        color="status",
        title="🧱 Historique du pipeline"
    )
    fig.update_layout(template="plotly_white", xaxis_title="Date", yaxis_title="Run ID")
    return dcc.Graph(figure=fig)


def kpi_pipeline():
    """Affiche les KPI globaux du pipeline."""
    df = load_view("dashboard_pipeline_runs")
    if df.empty:
        return html.Div("⚙️ Aucun run enregistré pour l’instant.")

    total_runs = len(df)
    success_rate = round(df["success_rate"].mean(), 1) if "success_rate" in df else 0
    avg_duration = round(df["avg_duration_sec"].mean(), 1) if "avg_duration_sec" in df else 0
    last_message = df["last_message"].iloc[0] if "last_message" in df and not df["last_message"].isna().all() else "Aucun message."

    card_style = {
        "flex": "1",
        "margin": "10px",
        "padding": "18px",
        "borderRadius": "12px",
        "backgroundColor": "white",
        "boxShadow": "0 2px 6px rgba(0,0,0,0.1)",
        "textAlign": "center"
    }

    return html.Div([
        html.H3("📊 Indicateurs de performance du pipeline", style={"textAlign": "center"}),
        html.Div([
            html.Div([html.H4("✅ Taux de succès"), html.H2(f"{success_rate} %")], style=card_style),
            html.Div([html.H4("⚙️ Total runs"), html.H2(total_runs)], style=card_style),
            html.Div([html.H4("⏱️ Durée moyenne"), html.H2(f"{avg_duration} s")], style=card_style),
            html.Div([html.H4("💬 Dernier message"),
                      html.P(last_message[:80] + ("..." if len(last_message) > 80 else ""))], style=card_style),
        ], style={"display": "flex", "justifyContent": "space-around"})
    ])

# ============================================================
# 🎨 Mise en page : barre latérale + contenu
# ============================================================
app = dash.Dash(__name__, suppress_callback_exceptions=True)
app.title = "Délice’Go — Dashboard Global"

sidebar_style = {
    "position": "fixed",
    "left": "0",
    "top": "0",
    "bottom": "0",
    "width": "240px",
    "backgroundColor": "#064e3b",  # vert profond Délice’Go
    "padding": "30px 10px",
    "color": "white",
}

content_style = {
    "marginLeft": "260px",
    "padding": "25px 40px",
    "backgroundColor": "#f8fafc",
    "minHeight": "100vh",
}

app.layout = html.Div([
    # === Sidebar ===
    html.Div([
        html.Img(
            src="https://i.imgur.com/3Bl8qRn.png",  # logo provisoire
            style={"width": "160px", "margin": "0 auto", "display": "block", "marginBottom": "30px"}
        ),
        html.H2("Délice’Go", style={"textAlign": "center", "fontWeight": "700"}),
        html.Hr(style={"borderColor": "#14532d"}),

        dcc.Tabs(
            id="tabs",
            value="forecast",
            vertical=True,
            children=[
                dcc.Tab(label="📈 Prévisions", value="forecast"),
                dcc.Tab(label="💡 Performances", value="metrics"),
                dcc.Tab(label="🎯 Précision", value="accuracy"),
                dcc.Tab(label="💶 Ventes", value="sales"),
                dcc.Tab(label="⚙️ Pipeline", value="pipeline"),
                dcc.Tab(label="KPI Pipeline", value="pipeline_kpi"),
            ],
            style={"marginTop": "40px"},
            colors={"border": "white", "primary": "#10b981", "background": "#064e3b"}
        )
    ], style=sidebar_style),

    # === Main content ===
    html.Div(id="tabs-content", style=content_style)
])

# ============================================================
# 🧭 Navigation entre onglets
# ============================================================
@app.callback(Output("tabs-content", "children"), Input("tabs", "value"))
def render_tab(tab):
    if tab == "forecast": return graph_forecast()
    if tab == "metrics": return graph_metrics()
    if tab == "accuracy": return graph_accuracy()
    if tab == "sales": return graph_sales()
    if tab == "pipeline": return graph_pipeline()
    if tab == "pipeline_kpi": return kpi_pipeline()
    return html.Div("⚠️ Onglet inconnu.", style={"color": "red"})

# ============================================================
# 🚀 Lancement serveur
# ============================================================
if __name__ == "__main__":
    print("✅ Dashboard Délice’Go lancé sur http://127.0.0.1:8050")
    app.run_server(debug=True, port=8050)
