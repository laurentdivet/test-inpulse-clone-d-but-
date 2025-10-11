#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
====================================================================
📊 Dashboard : dashboard_forecast.py
--------------------------------------------------------------------
Visualisation interactive des prévisions de ventes Inpulse-AI Clone.
Données sources :
  → Vue MySQL `dashboard_forecast`
  → Rafraîchie automatiquement par le pipeline nightly

Fonctionnalités :
✅ Courbes des ventes prédites par produit et date
✅ Filtres dynamiques (store_id, menu_item_id)
✅ Design responsive (Plotly Dash + Tailwind)
✅ Lecture sécurisée via SQLAlchemy
====================================================================
"""

import os
import sys
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
import dash
from dash import dcc, html, dash_table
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

# Connexion SQLAlchemy
from urllib.parse import quote_plus
safe_pwd = quote_plus(DB_PASSWORD)
DB_URL = f"mysql+pymysql://{DB_USER}:{safe_pwd}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DB_URL)

# ------------------------------------------------------------------
# 🧮 Chargement des données
# ------------------------------------------------------------------
def load_forecast_data() -> pd.DataFrame:
    """Charge la vue dashboard_forecast depuis MySQL."""
    query = """
        SELECT 
            store_id, 
            menu_item_id, 
            forecast_date, 
            predicted_sales_total, 
            model_version
        FROM dashboard_forecast
        ORDER BY forecast_date ASC
    """
    df = pd.read_sql(query, engine)
    df["forecast_date"] = pd.to_datetime(df["forecast_date"])
    return df

# ------------------------------------------------------------------
# 🎨 Création du dashboard Dash
# ------------------------------------------------------------------
app = dash.Dash(__name__, title="Inpulse-AI Forecast Dashboard")

# Charger initialement
df = load_forecast_data()

# Options dropdown
stores = sorted(df["store_id"].dropna().unique().tolist())
items = sorted(df["menu_item_id"].dropna().unique().tolist())

app.layout = html.Div(
    style={
        "fontFamily": "Poppins, sans-serif",
        "margin": "20px",
        "padding": "20px",
        "backgroundColor": "#fafafa",
    },
    children=[
        html.H1("📈 Tableau de bord des prévisions de ventes", style={"textAlign": "center"}),

        html.Div(
            style={"display": "flex", "justifyContent": "center", "gap": "20px", "marginBottom": "20px"},
            children=[
                html.Div([
                    html.Label("🏬 Sélection du magasin :"),
                    dcc.Dropdown(
                        id="store_filter",
                        options=[{"label": f"Store {s}", "value": s} for s in stores],
                        value=stores[0] if stores else None,
                        clearable=False,
                        style={"width": "250px"},
                    ),
                ]),
                html.Div([
                    html.Label("🍱 Produit :"),
                    dcc.Dropdown(
                        id="item_filter",
                        options=[{"label": f"Item {i}", "value": i} for i in items],
                        value=items[0] if items else None,
                        clearable=False,
                        style={"width": "250px"},
                    ),
                ]),
            ],
        ),

        dcc.Graph(id="forecast_chart", style={"height": "500px"}),

        html.H3("🧾 Données brutes", style={"marginTop": "30px"}),
        dash_table.DataTable(
            id="forecast_table",
            columns=[{"name": i, "id": i} for i in df.columns],
            data=df.to_dict("records"),
            page_size=10,
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "center", "padding": "8px"},
            style_header={"backgroundColor": "#007BFF", "color": "white"},
        ),
    ],
)

# ------------------------------------------------------------------
# 🔁 Callbacks dynamiques
# ------------------------------------------------------------------
@app.callback(
    [dash.Output("forecast_chart", "figure"),
     dash.Output("forecast_table", "data")],
    [dash.Input("store_filter", "value"),
     dash.Input("item_filter", "value")]
)
def update_dashboard(store_id, item_id):
    df = load_forecast_data()
    df_filtered = df.copy()

    if store_id is not None:
        df_filtered = df_filtered[df_filtered["store_id"] == store_id]
    if item_id is not None:
        df_filtered = df_filtered[df_filtered["menu_item_id"] == item_id]

    if df_filtered.empty:
        fig = px.line(title="Aucune donnée disponible")
    else:
        fig = px.line(
            df_filtered,
            x="forecast_date",
            y="predicted_sales_total",
            color="model_version",
            markers=True,
            title=f"Prévisions de ventes — Store {store_id}, Item {item_id}",
        )
        fig.update_layout(
            template="plotly_white",
            xaxis_title="Date",
            yaxis_title="Ventes prédites (€ ou unités)",
            font=dict(family="Poppins, sans-serif"),
        )

    return fig, df_filtered.to_dict("records")

# ------------------------------------------------------------------
# 🚀 Lancement serveur
# ------------------------------------------------------------------
if __name__ == "__main__":
    print("✅ Dashboard lancé sur http://127.0.0.1:8050/")
    app.run_server(debug=True, host="127.0.0.1", port=8050)
