#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
====================================================================
📊 Dashboard Comparatif : forecast vs actual
--------------------------------------------------------------------
Visualise les ventes réelles vs prédites à partir de forecast_details.

Données nécessaires :
- forecast_details (predicted_sales, actual_sales, forecast_date, store_id, menu_item_id)
- (optionnel) menu_items pour noms de produits

Fonctionnalités :
✅ Filtres : store_id, menu_item_id, période
✅ Graphique réel vs prédit (Plotly)
✅ KPI cards (MAE / RMSE / MAPE)
✅ Tableau détaillé exportable

Lancer :
    PYTHONPATH=. python3 backend/dashboard/dashboard_forecast_vs_actual.py
====================================================================
"""

import os
from urllib.parse import quote_plus
import numpy as np
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import plotly.graph_objects as go


# ------------------------------------------------------------------
# ⚙️  Chargement .env
# ------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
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
# 📦 Chargement des données
# ------------------------------------------------------------------
def load_forecast_vs_actual() -> pd.DataFrame:
    query = """
        SELECT
            fd.id,
            fd.store_id,
            fd.menu_item_id,
            fd.forecast_date,
            fd.predicted_sales,
            fd.actual_sales,
            fd.model_version
        FROM forecast_details fd
        ORDER BY fd.forecast_date ASC
    """
    df = pd.read_sql(query, engine)
    if not df.empty:
        df["forecast_date"] = pd.to_datetime(df["forecast_date"])
        df["predicted_sales"] = pd.to_numeric(df["predicted_sales"], errors="coerce").fillna(0)
        df["actual_sales"] = pd.to_numeric(df["actual_sales"], errors="coerce").fillna(0)
    return df


# ------------------------------------------------------------------
# 🧮 Calculs d'erreurs
# ------------------------------------------------------------------
def compute_metrics(df: pd.DataFrame):
    if df.empty:
        return {"mae": 0, "rmse": 0, "mape": 0}

    df = df.copy()
    df["error"] = df["predicted_sales"] - df["actual_sales"]
    mae = np.mean(np.abs(df["error"]))
    rmse = np.sqrt(np.mean(df["error"] ** 2))
    valid = df["actual_sales"].replace(0, np.nan)
    mape = np.mean(np.abs(df["error"] / valid)) * 100 if not valid.isna().all() else 0
    return {"mae": mae, "rmse": rmse, "mape": mape}


# ------------------------------------------------------------------
# 🎨 Utilitaires d'affichage
# ------------------------------------------------------------------
def _fmt(v, dec=2):
    try:
        return f"{float(v):.{dec}f}"
    except Exception:
        return "—"


def _kpi_card(title, value, unit=""):
    return html.Div(
        style={
            "backgroundColor": "#fff",
            "border": "1px solid #eaeaea",
            "borderRadius": "12px",
            "padding": "14px",
            "textAlign": "center",
            "boxShadow": "0 1px 3px rgba(0,0,0,0.06)",
        },
        children=[
            html.Div(title, style={"fontWeight": 600, "fontSize": "14px", "color": "#666"}),
            html.Div(f"{value}{unit}", style={"fontWeight": 700, "fontSize": "26px", "marginTop": "6px"}),
        ],
    )


# ------------------------------------------------------------------
# 🚀 App Dash
# ------------------------------------------------------------------
app = dash.Dash(__name__, title="Inpulse-AI — Forecast vs Actual")

_init_df = load_forecast_vs_actual()
store_opts = sorted(_init_df["store_id"].dropna().unique().tolist()) if not _init_df.empty else []
item_opts = sorted(_init_df["menu_item_id"].dropna().unique().tolist()) if not _init_df.empty else []

app.layout = html.Div(
    style={"fontFamily": "Inter, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif",
           "margin": "18px", "padding": "10px"},
    children=[
        html.H1("📈 Comparatif Réel vs Prédit", style={"textAlign": "center"}),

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
                        style={"minWidth": "220px"},
                    ),
                ]),
                html.Div([
                    html.Label("🍱 Menu Item"),
                    dcc.Dropdown(
                        id="item_filter",
                        options=[{"label": f"Item {i}", "value": i} for i in item_opts],
                        value=item_opts[0] if item_opts else None,
                        clearable=False,
                        style={"minWidth": "220px"},
                    ),
                ]),
            ],
        ),

        html.Br(),

        # KPI cards
        html.Div(
            id="kpi_container",
            style={"display": "grid", "gridTemplateColumns": "repeat(3, 1fr)", "gap": "10px"},
            children=[
                html.Div(id="kpi_mae"),
                html.Div(id="kpi_rmse"),
                html.Div(id="kpi_mape"),
            ],
        ),

        html.Br(),

        # Graphique
        dcc.Graph(id="forecast_chart", style={"height": "520px"}),

        html.H3("🧾 Détails prévision vs réel", style={"marginTop": "12px"}),

        dash_table.DataTable(
            id="forecast_table",
            columns=[{"name": c, "id": c} for c in [
                "forecast_date", "store_id", "menu_item_id",
                "predicted_sales", "actual_sales", "error_abs", "error_pct"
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
        Output("forecast_chart", "figure"),
        Output("forecast_table", "data"),
        Output("kpi_mae", "children"),
        Output("kpi_rmse", "children"),
        Output("kpi_mape", "children"),
    ],
    [
        Input("store_filter", "value"),
        Input("item_filter", "value"),
    ],
)
def update_dashboard(store_id, item_id):
    df = load_forecast_vs_actual()
    if df.empty:
        return go.Figure(), [], _kpi_card("MAE", "—"), _kpi_card("RMSE", "—"), _kpi_card("MAPE", "—")

    if store_id:
        df = df[df["store_id"] == store_id]
    if item_id:
        df = df[df["menu_item_id"] == item_id]

    # Calcul des métriques
    metrics = compute_metrics(df)

    # Graph
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["forecast_date"], y=df["actual_sales"], name="Ventes Réelles",
        mode="lines+markers", line=dict(color="green")
    ))
    fig.add_trace(go.Scatter(
        x=df["forecast_date"], y=df["predicted_sales"], name="Prévisions",
        mode="lines+markers", line=dict(color="orange", dash="dot")
    ))
    fig.update_layout(
        template="plotly_white",
        title=f"Comparatif — Store {store_id} / Item {item_id}",
        xaxis_title="Date",
        yaxis_title="Ventes",
        legend_title="Type",
    )

    # Table
    df["error_abs"] = (df["predicted_sales"] - df["actual_sales"]).abs().round(2)
    df["error_pct"] = np.where(df["actual_sales"] > 0,
                               (df["error_abs"] / df["actual_sales"] * 100).round(1),
                               None)
    table_data = df[[
        "forecast_date", "store_id", "menu_item_id", "predicted_sales", "actual_sales", "error_abs", "error_pct"
    ]].sort_values("forecast_date", ascending=False).to_dict("records")

    return (
        fig,
        table_data,
        _kpi_card("MAE", _fmt(metrics["mae"])),
        _kpi_card("RMSE", _fmt(metrics["rmse"])),
        _kpi_card("MAPE (%)", _fmt(metrics["mape"])),
    )


# ------------------------------------------------------------------
# 🚀 Run
# ------------------------------------------------------------------
if __name__ == "__main__":
    print("✅ Dashboard Forecast vs Actual lancé sur http://127.0.0.1:8051/")
    app.run_server(debug=True, host="127.0.0.1", port=8051)
