#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📈 Dashboard : Customer Orders (Délice’Go v13.4 FULL STABLE ✅)
------------------------------------------------------------
Affiche la synthèse consolidée des commandes clients :

 • Indicateurs globaux (CA, commandes, clients)
 • Meilleur magasin (CA & commandes)
 • Meilleur produit (CA & quantités)
 • Graphiques Top 5 magasins & produits

Données issues des vues SQL :
    → view_customer_orders_dashboard
    → view_customer_orders_by_store
    → view_customer_orders_by_item
============================================================
"""

from __future__ import annotations
import pandas as pd
import plotly.express as px
from dash import Dash, html, dcc
from sqlalchemy import text
from backend.db import SessionLocal
from backend.config import load_env

# ============================================================
# ⚙️ Initialisation environnement & connexion
# ============================================================
load_env()
session = SessionLocal()
engine = session.get_bind()


# ============================================================
# 🧩 Récupération des données SQL
# ============================================================
def fetch_customer_orders_data() -> dict[str, pd.DataFrame]:
    """Charge toutes les vues nécessaires depuis la base."""
    views = {
        "summary": "view_customer_orders_dashboard",
        "stores": "view_customer_orders_by_store",
        "items": "view_customer_orders_by_item",
    }

    dataframes = {}
    for key, view_name in views.items():
        try:
            df = pd.read_sql(text(f"SELECT * FROM {view_name}"), engine)
            dataframes[key] = df
        except Exception as e:
            print(f"⚠️ Impossible de charger {view_name} : {e}")
            dataframes[key] = pd.DataFrame()
    return dataframes


# ============================================================
# 🎨 Layout principal
# ============================================================
def create_dashboard():
    """Construit le dashboard complet."""
    app = Dash(__name__)
    app.title = "Délice’Go – Commandes Clients"

    data = fetch_customer_orders_data()
    summary_df = data["summary"]
    stores_df = data["stores"]
    items_df = data["items"]

    summary = summary_df.iloc[0] if not summary_df.empty else None

    # === Sécurisation des valeurs numériques ===
    def safe_num(value, default=0.0):
        """Convertit None, NaN ou vide en valeur numérique par défaut."""
        try:
            if pd.isna(value) or value in (None, "", "NULL"):
                return default
            return float(value)
        except Exception:
            return default

    # === KPI Cards ===
    kpi_cards = []
    if summary is not None:
        total_revenue = safe_num(summary.get("total_revenue_global"))
        total_orders = int(safe_num(summary.get("total_orders_global")))
        total_customers = int(safe_num(summary.get("total_customers_global")))
        avg_order_value = safe_num(summary.get("avg_order_value_global"))

        kpi_cards = [
            html.Div(
                className="bg-white shadow rounded-2xl p-4 text-center",
                children=[
                    html.H4("💰 Chiffre d’affaires total", className="text-gray-500 text-sm"),
                    html.H2(f"{total_revenue:,.0f} €", className="text-2xl font-bold text-green-600"),
                ],
            ),
            html.Div(
                className="bg-white shadow rounded-2xl p-4 text-center",
                children=[
                    html.H4("🧾 Commandes", className="text-gray-500 text-sm"),
                    html.H2(f"{total_orders:,}", className="text-2xl font-bold text-blue-600"),
                ],
            ),
            html.Div(
                className="bg-white shadow rounded-2xl p-4 text-center",
                children=[
                    html.H4("👥 Clients uniques", className="text-gray-500 text-sm"),
                    html.H2(f"{total_customers:,}", className="text-2xl font-bold text-purple-600"),
                ],
            ),
            html.Div(
                className="bg-white shadow rounded-2xl p-4 text-center",
                children=[
                    html.H4("🛒 Panier moyen", className="text-gray-500 text-sm"),
                    html.H2(f"{avg_order_value:,.2f} €", className="text-2xl font-bold text-orange-500"),
                ],
            ),
        ]
    else:
        kpi_cards = [
            html.Div(
                className="col-span-4 bg-yellow-50 text-center p-6 rounded-2xl shadow",
                children="⚠️ Aucune donnée disponible dans la base pour les commandes clients.",
            )
        ]

    # === Graphiques ===
    fig_stores = None
    fig_items = None

    if not stores_df.empty:
        fig_stores = px.bar(
            stores_df.sort_values("total_revenue", ascending=False).head(5),
            x="store_name",
            y="total_revenue",
            color="store_name",
            title="🏬 Top 5 Magasins par Chiffre d’Affaires",
            labels={"store_name": "Magasin", "total_revenue": "Chiffre d’affaires (€)"},
        )

    if not items_df.empty:
        fig_items = px.bar(
            items_df.sort_values("total_revenue", ascending=False).head(5),
            x="menu_item_name",
            y="total_revenue",
            color="category",
            title="🍱 Top 5 Produits par Chiffre d’Affaires",
            labels={
                "menu_item_name": "Produit",
                "total_revenue": "Chiffre d’affaires (€)",
                "category": "Catégorie",
            },
        )

    # === Layout global ===
    app.layout = html.Div(
        className="p-6 bg-gray-50 min-h-screen",
        children=[
            html.H1("📊 Tableau de bord — Commandes Clients", className="text-3xl font-bold mb-6 text-gray-800"),
            html.Div(className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8", children=kpi_cards),
            html.Div(
                className="grid grid-cols-1 md:grid-cols-2 gap-6",
                children=[
                    html.Div(
                        className="bg-white rounded-2xl shadow p-4",
                        children=[
                            html.H3("🏬 Répartition par magasin", className="text-lg font-semibold mb-2 text-gray-700"),
                            dcc.Graph(figure=fig_stores) if fig_stores else html.P("Aucune donnée disponible."),
                        ],
                    ),
                    html.Div(
                        className="bg-white rounded-2xl shadow p-4",
                        children=[
                            html.H3("🍱 Répartition par produit", className="text-lg font-semibold mb-2 text-gray-700"),
                            dcc.Graph(figure=fig_items) if fig_items else html.P("Aucune donnée disponible."),
                        ],
                    ),
                ],
            ),
            html.Footer(
                className="mt-10 text-center text-sm text-gray-400",
                children="Délice’Go Dashboard v13.4 • Données consolidées en temps réel",
            ),
        ],
    )

    return app


# ============================================================
# 🚀 Lancement du serveur Dash
# ============================================================
if __name__ == "__main__":
    app = create_dashboard()
    app.run(debug=True, port=8050)
