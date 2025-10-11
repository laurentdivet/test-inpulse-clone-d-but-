#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
====================================================================
📊 Dashboard Performance : dashboard_forecast_metrics.py
--------------------------------------------------------------------
Visualisation des erreurs de prévision (MAE, RMSE, MAPE)
calculées dans la vue MySQL `dashboard_forecast_metrics`.

Fonctionnalités :
✅ Lecture SQL (SQLAlchemy) avec .env à la racine ou backend/.env
✅ Filtres store_id / menu_item_id
✅ KPI Cards (MAE, RMSE, MAPE, #samples)
✅ Graphique temporel des erreurs
✅ Tableau filtrable/exportable

Lancer :
    PYTHONPATH=. python3 backend/dashboard/dashboard_forecast_metrics.py
====================================================================
"""

import os
from urllib.parse import quote_plus
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import plotly.express as px


# ------------------------------------------------------------------
# ⚙️  Chargement des variables d'environnement
# ------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))         # backend/dashboard
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))   # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
load_dotenv(dotenv_backend if os.path.exists(dotenv_backend) else dotenv_root)

DB_USER = os.getenv("DB_USER", "inpulse")
DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

safe_pwd = quote_plus(DB_PASSWORD)
DB_URL = f"mysql+pymysql://{DB_USER}:{safe_pwd}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DB_URL)


# ------------------------------------------------------------------
# 🎨 Fonctions utilitaires d'affichage
# ------------------------------------------------------------------
def _fmt(x, decimals=2):
    try:
        if x is None:
            return "—"
        return f"{float(x):.{decimals}f}"
    except Exception:
        return "—"


def _kpi_style(bg="#fff"):
    return {
        "backgroundColor": bg,
        "border": "1px solid #eaeaea",
        "borderRadius": "12px",
        "padding": "14px",
        "boxShadow": "0 1px 3px rgba(0,0,0,0.06)",
        "textAlign": "center",
    }


def _kpi_card(title: str, value: str):
    return html.Div(
        children=[
            html.Div(title, style={"fontWeight": 600, "fontSize": "14px", "color": "#666"}),
            html.Div(value, style={"fontWeight": 700, "fontSize": "28px", "marginTop": "6px"}),
        ]
    )


# ------------------------------------------------------------------
# 🧮 Chargement des données
# ------------------------------------------------------------------
def load_metrics() -> pd.DataFrame:
    query = """
        SELECT
            store_id,
            menu_item_id,
            forecast_date,
            mae,
            rmse,
            mape,
            samples_count,
            model_version,
            forecast_date_created
        FROM dashboard_forecast_metrics
        ORDER BY forecast_date ASC
    """
    df = pd.read_sql(query, engine)
    if not df.empty:
        df["forecast_date"] = pd.to_datetime(df["forecast_date"])
        for c in ["mae", "rmse", "mape"]:
            if c in df.columns:
                df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


# ------------------------------------------------------------------
# 🎨 Création de l'app Dash
# ------------------------------------------------------------------
app = dash.Dash(__name__, title="Inpulse-AI — Forecast Metrics")

_init_df = load_metrics()
store_opts = sorted(_init_df["store_id"].dropna().unique().tolist()) if not _init_df.empty else []
item_opts = sorted(_init_df["menu_item_id"].dropna().unique().tolist()) if not _init_df.empty else []

app.layout = html.Div(
    style={"fontFamily": "Inter, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif",
           "margin": "18px", "padding": "10px"},
    children=[
        html.H1("📊 Forecast Performance — MAE / RMSE / MAPE", style={"textAlign": "center"}),

        # Filtres
        html.Div(
            style={"display": "flex", "gap": "12px", "flexWrap": "wrap", "justifyContent": "center"},
            children=[
                html.Div([
                    html.Label("🏬 Store"),
                    dcc.Dropdown(
                        id="store_filter",
                        options=[{"label": f"Store {s}", "value": s} for s in store_opts],
                        value=store_opts[0] if store_opts else None,
                        clearable=False,
                        style={"minWidth": "200px"},
                    ),
                ]),
                html.Div([
                    html.Label("🍱 Menu Item"),
                    dcc.Dropdown(
                        id="item_filter",
                        options=[{"label": f"Item {i}", "value": i} for i in item_opts],
                        value=item_opts[0] if item_opts else None,
                        clearable=False,
                        style={"minWidth": "200px"},
                    ),
                ]),
            ],
        ),

        html.Br(),

        # KPI Cards
        html.Div(
            id="kpi_container",
            style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)", "gap": "12px"},
            children=[
                html.Div(id="kpi_mae", style=_kpi_style()),
                html.Div(id="kpi_rmse", style=_kpi_style()),
                html.Div(id="kpi_mape", style=_kpi_style()),
                html.Div(id="kpi_samples", style=_kpi_style()),
            ],
        ),

        html.Br(),

        # Graphique
        dcc.Graph(id="metrics_chart", style={"height": "520px"}),

        html.H3("🧾 Détails des métriques", style={"marginTop": "12px"}),
        dash_table.DataTable(
            id="metrics_table",
            columns=[{"name": c, "id": c} for c in [
                "forecast_date", "store_id", "menu_item_id", "mae", "rmse", "mape",
                "samples_count", "model_version", "forecast_date_created"
            ]],
            data=[],
            page_size=12,
            filter_action="native",
            sort_action="native",
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "center", "padding": "6px"},
            style_header={"backgroundColor": "#1f77b4", "color": "white", "fontWeight": "600"},
            export_format="csv",
        ),
    ],
)


# ------------------------------------------------------------------
# 🔁 Callbacks
# ------------------------------------------------------------------
@app.callback(
    [
        Output("metrics_chart", "figure"),
        Output("metrics_table", "data"),
        Output("kpi_mae", "children"),
        Output("kpi_rmse", "children"),
        Output("kpi_mape", "children"),
        Output("kpi_samples", "children"),
    ],
    [
        Input("store_filter", "value"),
        Input("item_filter", "value"),
    ],
)
def update_dashboard(store_id, item_id):
    df = load_metrics()
    if df.empty:
        fig = px.line(title="Aucune donnée disponible")
        return fig, [], _kpi_card("MAE", "—"), _kpi_card("RMSE", "—"), _kpi_card("MAPE", "—"), _kpi_card("#Samples", "0")

    if store_id:
        df = df[df["store_id"] == store_id]
    if item_id:
        df = df[df["menu_item_id"] == item_id]

    kpi_mae = _fmt(df["mae"].mean())
    kpi_rmse = _fmt(df["rmse"].mean())
    kpi_mape = _fmt(df["mape"].mean())
    kpi_samples = f"{int(df['samples_count'].sum())}" if not df.empty else "0"

    # Graphique
    df_long = df.melt(id_vars=["forecast_date"], value_vars=["mae", "rmse", "mape"],
                      var_name="metric", value_name="value")
    fig = px.line(df_long, x="forecast_date", y="value", color="metric",
                  title=f"Évolution des erreurs — Store {store_id} / Item {item_id}",
                  markers=True, template="plotly_white")

    # Table
    table_data = df.sort_values("forecast_date", ascending=False).to_dict("records")

    return (
        fig,
        table_data,
        _kpi_card("MAE", kpi_mae),
        _kpi_card("RMSE", kpi_rmse),
        _kpi_card("MAPE (%)", kpi_mape),
        _kpi_card("#Samples", kpi_samples),
    )


# ------------------------------------------------------------------
# 🚀 Lancement
# ------------------------------------------------------------------
if __name__ == "__main__":
    print("✅ Dashboard Metrics lancé sur http://127.0.0.1:8050/")
    app.run_server(debug=True, host="127.0.0.1", port=8050)
