#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Dashboard : Commandes Clients (Délice’Go v10.9.0 Stable ✅)
------------------------------------------------------------
Visualise les données via l’API interne :
  - /api/internal/customer-orders/summary
  - /api/internal/customer-orders/by-store
  - /api/internal/customer-orders/by-item

Composants :
 • Indicateurs clés (commandes, clients, CA, panier moyen)
 • Graphique barres : CA par magasin
 • Graphique barres : CA par produit (Top 10)
============================================================
"""

from __future__ import annotations
import requests
import pandas as pd
from dash import Dash, html, dcc
import plotly.express as px

# ============================================================
# 🌍 Configuration API
# ============================================================
API_BASE = "http://127.0.0.1:8000/api/internal/customer-orders"


# ============================================================
# 🔧 Fonction de récupération des données depuis FastAPI
# ============================================================
def fetch_data(endpoint: str) -> pd.DataFrame:
    """Charge un DataFrame depuis une route API (endpoint)."""
    url = f"{API_BASE}/{endpoint}"
    try:
        r = requests.get(url, timeout=5)
        if r.status_code == 200:
            data = r.json()
            if isinstance(data, dict):
                data = [data]
            return pd.DataFrame(data)
        print(f"⚠️ Erreur {r.status_code} sur {endpoint}")
        return pd.DataFrame()
    except Exception as e:
        print(f"💥 Échec appel API {endpoint}: {e}")
        return pd.DataFrame()


# ============================================================
# 🧩 Layout principal
# ============================================================
def register_layout(app: Dash):
    """Initialise le layout Dash Customer Orders."""

    # === Chargement des datasets ===
    df_summary = fetch_data("summary")
    df_store = fetch_data("by-store")
    df_item = fetch_data("by-item")

    # === Bloc résumé (KPIs) ===
    summary = df_summary.iloc[0] if not df_summary.empty else {}
    total_orders = int(summary.get("total_orders", 0))
    total_customers = int(summary.get("total_customers", 0))
    total_revenue = float(summary.get("total_revenue", 0))
    avg_order_value = float(summary.get("avg_order_value", 0))

    # === Graphique : CA par magasin ===
    fig_store = None
    if not df_store.empty:
        fig_store = px.bar(
            df_store,
            x="store_name",
            y="total_revenue",
            color="store_name",
            text_auto=".2s",
            title="💰 Chiffre d’affaires par magasin (€)",
            color_discrete_sequence=px.colors.qualitative.Safe,
        )
        fig_store.update_layout(
            showlegend=False,
            xaxis_title="Magasin",
            yaxis_title="CA (€)",
            plot_bgcolor="#ffffff",
            paper_bgcolor="#f9fafb",
            font_color="#111827",
        )

    # === Graphique : CA par produit (Top 10) ===
    fig_item = None
    if not df_item.empty:
        df_item_sorted = df_item.nlargest(10, "total_revenue")
        fig_item = px.bar(
            df_item_sorted,
            x="menu_item_name",
            y="total_revenue",
            color="category",
            text_auto=".2s",
            title="🥗 Top 10 produits par chiffre d’affaires (€)",
            color_discrete_sequence=px.colors.qualitative.Pastel,
        )
        fig_item.update_layout(
            xaxis_title="Produit",
            yaxis_title="CA (€)",
            plot_bgcolor="#ffffff",
            paper_bgcolor="#f9fafb",
            font_color="#111827",
        )

    # === Layout principal ===
    app.layout = html.Div(
        [
            html.H1(
                "📦 Tableau de bord – Commandes Clients (LIVE)",
                style={"textAlign": "center", "color": "#065f46", "marginBottom": "2rem"},
            ),

            # === Indicateurs clés ===
            html.Div(
                [
                    html.Div([
                        html.H3("Commandes", style={"color": "#111827"}),
                        html.H2(f"{total_orders:,}".replace(",", " "), style={"color": "#0284c7"}),
                    ], className="card"),

                    html.Div([
                        html.H3("Clients", style={"color": "#111827"}),
                        html.H2(f"{total_customers:,}".replace(",", " "), style={"color": "#10b981"}),
                    ], className="card"),

                    html.Div([
                        html.H3("CA Total (€)", style={"color": "#111827"}),
                        html.H2(f"{total_revenue:,.0f}".replace(",", " "), style={"color": "#f59e0b"}),
                    ], className="card"),

                    html.Div([
                        html.H3("Panier Moyen (€)", style={"color": "#111827"}),
                        html.H2(f"{avg_order_value:,.2f}".replace(",", " "), style={"color": "#9333ea"}),
                    ], className="card"),
                ],
                style={
                    "display": "grid",
                    "gridTemplateColumns": "repeat(auto-fit, minmax(200px, 1fr))",
                    "gap": "20px",
                    "marginBottom": "40px",
                    "textAlign": "center",
                    "backgroundColor": "#f9fafb",
                },
            ),

            # === Graphiques ===
            html.Div(
                [
                    dcc.Graph(figure=fig_store) if fig_store else html.P("Aucune donnée disponible par magasin."),
                    dcc.Graph(figure=fig_item) if fig_item else html.P("Aucune donnée disponible par produit."),
                ],
                style={"display": "flex", "flexWrap": "wrap", "justifyContent": "space-around"},
            ),
        ],
        style={
            "maxWidth": "1200px",
            "margin": "auto",
            "padding": "20px",
            "fontFamily": "Arial, sans-serif",
            "backgroundColor": "#ffffff",
        },
    )

    print("✅ Dashboard Customer Orders chargé avec succès.")


# ============================================================
# 🧪 Exécution directe (debug local)
# ============================================================
if __name__ == "__main__":
    app = Dash(__name__)
    register_layout(app)
    app.run_server(debug=True, port=8055)
