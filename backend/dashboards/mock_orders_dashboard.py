#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Dashboard LIVE : Commandes Clients (Mock API)
------------------------------------------------------------
Visualisation des commandes récupérées en direct depuis
l’API FastAPI `/api/customers/{id}/orders`
 - Total des ventes par jour
 - Répartition des ventes par produit
============================================================
"""

from dash import Dash, html, dcc
import plotly.express as px
import pandas as pd
import requests
from datetime import datetime
import os

# ============================================================
# 🌍 Configuration API
# ============================================================
API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
CUSTOMER_ID = os.getenv("MOCK_CUSTOMER_ID", "1")


# ============================================================
# 🔄 Fonction de récupération des données
# ============================================================
def fetch_orders() -> list[dict]:
    """Appelle l’API FastAPI pour récupérer les commandes mockées."""
    url = f"{API_BASE}/api/customers/{CUSTOMER_ID}/orders"
    try:
        res = requests.get(url, timeout=5)
        res.raise_for_status()
        data = res.json()
        if not isinstance(data, list):
            raise ValueError("Format inattendu de la réponse API")
        return data
    except Exception as e:
        print(f"❌ Erreur API mock-orders: {e}")
        return []


# ============================================================
# 🧮 Transformation en DataFrames Plotly
# ============================================================
def build_dataframes(orders: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Transforme les commandes mockées en DataFrames utilisables par Plotly."""
    rows = []
    for order in orders:
        try:
            order_date = (
                datetime.fromisoformat(order.get("date"))
                if isinstance(order.get("date"), str)
                else order.get("date")
            )
            for item in order.get("items", []):
                rows.append(
                    {
                        "date": order_date.date() if order_date else None,
                        "product": item.get("name", "Inconnu"),
                        "qty": item.get("qty", 1),
                        "revenue": item.get("qty", 1) * item.get("price", 0),
                    }
                )
        except Exception as e:
            print(f"⚠️ Erreur parsing commande : {e}")

    if not rows:
        return pd.DataFrame(), pd.DataFrame()

    df = pd.DataFrame(rows).dropna()

    df_total_by_day = (
        df.groupby("date")["revenue"].sum().reset_index().sort_values("date")
    )
    df_by_product = (
        df.groupby("product")["revenue"]
        .sum()
        .reset_index()
        .sort_values("revenue", ascending=False)
    )

    return df_total_by_day, df_by_product


# ============================================================
# 🖼️ Layout principal (Dash)
# ============================================================
def register_layout(dash_app: Dash):
    """Construit le layout du dashboard LIVE."""
    orders = fetch_orders()
    df_total_by_day, df_by_product = build_dataframes(orders)

    # === Aucun résultat disponible ===
    if df_total_by_day.empty:
        dash_app.layout = html.Div(
            style={"backgroundColor": "#f9fafb", "padding": "3rem"},
            children=[
                html.H1(
                    "📊 Délice’Go – Commandes Mock (LIVE)",
                    style={"textAlign": "center", "color": "#065f46"},
                ),
                html.P(
                    "Aucune donnée disponible. Vérifie que le backend est actif sur "
                    f"{API_BASE}/api/customers/{CUSTOMER_ID}/orders.",
                    style={"textAlign": "center", "color": "#b91c1c"},
                ),
            ],
        )
        return

    # === Graphique 1 : Ventes totales par jour ===
    fig_total = px.bar(
        df_total_by_day,
        x="date",
        y="revenue",
        title="💰 Ventes totales par jour",
        text_auto=".2f",
        color_discrete_sequence=["#10B981"],
    )
    fig_total.update_layout(
        xaxis_title="Date",
        yaxis_title="Chiffre d'affaires (€)",
        plot_bgcolor="#ffffff",
        paper_bgcolor="#f9fafb",
        font_color="#111827",
    )

    # === Graphique 2 : Répartition par produit ===
    fig_products = px.pie(
        df_by_product,
        values="revenue",
        names="product",
        title="🥗 Répartition des ventes par produit",
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig_products.update_traces(textposition="inside", textinfo="percent+label")

    # === Layout final ===
    dash_app.layout = html.Div(
        style={"backgroundColor": "#f9fafb", "padding": "2rem"},
        children=[
            html.H1(
                "📊 Délice’Go – Commandes Mock (LIVE)",
                style={
                    "textAlign": "center",
                    "color": "#065f46",
                    "marginBottom": "0.5rem",
                },
            ),
            html.P(
                f"Données récupérées en direct depuis {API_BASE}/api/customers/{CUSTOMER_ID}/orders",
                style={
                    "textAlign": "center",
                    "color": "#4b5563",
                    "marginBottom": "2rem",
                },
            ),
            html.Div(
                style={
                    "display": "flex",
                    "justifyContent": "space-around",
                    "flexWrap": "wrap",
                },
                children=[
                    html.Div(
                        style={"width": "45%", "minWidth": "320px"},
                        children=[dcc.Graph(figure=fig_total)],
                    ),
                    html.Div(
                        style={"width": "45%", "minWidth": "320px"},
                        children=[dcc.Graph(figure=fig_products)],
                    ),
                ],
            ),
        ],
    )
