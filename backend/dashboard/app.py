#!/usr/bin/env python3
"""
======================================================================
🎯 Dashboard Inpulse-AI Clone
----------------------------------------------------------------------
Visualisation interactive des ventes réelles et prévisions générées
par le pipeline (prepare_dataset.py + train_model.py + predict_sales.py).

- Lit automatiquement les exports CSV :
    • backend/exports/dataset_sales_latest.csv
    • backend/exports/predictions/predictions_latest.csv
- Fusionne les données pour comparaison
- Graphique interactif (Plotly)
- Sélecteur de produit
- Rafraîchissement auto toutes les 30 secondes
======================================================================
"""

import os
import pandas as pd
from dash import Dash, html, dcc, Input, Output
import plotly.express as px

# ============================================================
# ⚙️ Configuration des chemins
# ============================================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXPORT_DIR = os.path.join(BASE_DIR, "exports")
PRED_DIR = os.path.join(EXPORT_DIR, "predictions")

SALES_CSV = os.path.join(EXPORT_DIR, "dataset_sales_latest.csv")
PRED_CSV = os.path.join(PRED_DIR, "predictions_latest.csv")

# ============================================================
# 📥 Chargement initial
# ============================================================
def load_data():
    """Charge et fusionne ventes réelles + prévisions."""
    if not os.path.exists(SALES_CSV):
        raise FileNotFoundError(f"Fichier ventes introuvable : {SALES_CSV}")
    if not os.path.exists(PRED_CSV):
        raise FileNotFoundError(f"Fichier prévisions introuvable : {PRED_CSV}")

    df_sales = pd.read_csv(SALES_CSV, parse_dates=["date"])
    df_pred = pd.read_csv(PRED_CSV, parse_dates=["date"])

    # Normalisation des noms
    df_sales["type"] = "Ventes réelles"
    df_sales.rename(columns={"qty": "value"}, inplace=True)

    df_pred["type"] = "Prévisions"
    df_pred.rename(columns={"predicted_sales": "value"}, inplace=True)

    # Colonnes minimales
    df_sales = df_sales[["date", "sku", "value", "type"]]
    df_pred = df_pred[["date", "sku", "value", "type"]]

    df = pd.concat([df_sales, df_pred], ignore_index=True)
    df = df.sort_values(["sku", "date"])
    return df


# ============================================================
# 🚀 Application Dash
# ============================================================
app = Dash(__name__, title="Inpulse-AI Dashboard")
app.title = "Inpulse-AI Dashboard"

# Chargement initial
df = load_data()
available_skus = sorted(df["sku"].unique())

# ============================================================
# 🧱 Layout
# ============================================================
app.layout = html.Div(
    style={"fontFamily": "Arial, sans-serif", "padding": "20px"},
    children=[
        html.H1("📊 Dashboard Prévisions Inpulse-AI Clone"),
        html.P("Comparaison entre ventes réelles et prévisions générées par le pipeline."),

        html.Div([
            html.Label("Choisir un produit (SKU) :", style={"fontWeight": "bold"}),
            dcc.Dropdown(
                id="sku-dropdown",
                options=[{"label": sku, "value": sku} for sku in available_skus],
                value=available_skus[0] if available_skus else None,
                clearable=False,
                style={"width": "400px"}
            ),
        ], style={"marginBottom": "20px"}),

        dcc.Graph(id="sales-forecast-graph"),

        html.Div(id="last-refresh", style={"marginTop": "10px", "color": "#555"}),

        # Intervalle de rafraîchissement (30 sec)
        dcc.Interval(id="refresh-interval", interval=30 * 1000, n_intervals=0)
    ]
)

# ============================================================
# 🔁 Callback : mise à jour du graphique
# ============================================================
@app.callback(
    Output("sales-forecast-graph", "figure"),
    Output("last-refresh", "children"),
    Input("sku-dropdown", "value"),
    Input("refresh-interval", "n_intervals")
)
def update_chart(selected_sku, n):
    """Recharge les CSV et met à jour le graphique toutes les 30 secondes."""
    try:
        df = load_data()
    except Exception as e:
        return px.scatter(title=f"Erreur : {e}"), f"⚠️ Impossible de charger les données ({e})"

    if not selected_sku:
        return px.scatter(title="Aucun produit sélectionné"), "Aucun produit sélectionné."

    df_sku = df[df["sku"] == selected_sku]

    fig = px.line(
        df_sku,
        x="date", y="value", color="type",
        markers=True,
        title=f"Évolution des ventes et prévisions — {selected_sku}",
        labels={"value": "Ventes", "date": "Date"},
        template="plotly_white"
    )
    fig.update_traces(line=dict(width=3))
    fig.update_layout(legend_title_text="Type", hovermode="x unified")

    last_update = f"⏱️ Dernière mise à jour : {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}"
    return fig, last_update


# ============================================================
# 🧩 Lancement
# ============================================================
if __name__ == "__main__":
    port = int(os.getenv("DASH_PORT", 8050))
    print(f"🌐 Dashboard disponible sur http://127.0.0.1:{port}")
    app.run_server(debug=True, port=port)
