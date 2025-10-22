#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📈 Dashboard : Customer Orders (Délice’Go v10.8.4 FULL STABLE ✅)
------------------------------------------------------------
Affiche la synthèse consolidée des commandes clients :

 • Indicateurs globaux (CA, commandes, clients)
 • Meilleur magasin (CA & commandes)
 • Meilleur produit (CA & quantités)
 • Graphique barres Top 5 magasins & produits

Données issues de la vue SQL :
    → view_customer_orders_dashboard
    → view_customer_orders_by_store
    → view_customer_orders_by_item
============================================================
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
from dash import html, dcc
from sqlalchemy.orm import Session
from backend.db import get_session
from backend.models.views.customer_orders_views import (
    ViewCustomerOrdersDashboard,
    ViewCustomerOrdersByStore,
    ViewCustomerOrdersByItem,
)

# ============================================================
# 🧩 Utilitaire : Récupération des données SQL
# ============================================================
def fetch_customer_orders_data() -> dict[str, pd.DataFrame]:
    """Charge toutes les vues nécessaires depuis la base."""
    with get_session() as db:  # type: Session
        summary = pd.read_sql(db.query(ViewCustomerOrdersDashboard).statement, db.bind)
        stores = pd.read_sql(db.query(ViewCustomerOrdersByStore).statement, db.bind)
        items = pd.read_sql(db.query(ViewCustomerOrdersByItem).statement, db.bind)
    return {"summary": summary, "stores": stores, "items": items}


# ============================================================
# 🎨 Layout principal
# ============================================================
def register_layout(app):
    """Construit le layout Dash complet pour /dashboard/customer-orders."""

    data = fetch_customer_orders_data()
    summary = data["summary"].iloc[0] if not data["summary"].empty else None
    stores = data["stores"]
    items = data["items"]

    # === KPI Cards ===
    kpi_cards = []
    if summary is not None:
        kpi_cards = [
            html.Div(
                className="bg-white shadow rounded-2xl p-4 text-center",
                children=[
                    html.H4("💰 Chiffre d’affaires total", className="text-gray-500 text-sm"),
                    html.H2(f"{summary.total_revenue_global:,.0f} €", className="text-2xl font-bold text-green-600"),
                ],
            ),
            html.Div(
                className="bg-white shadow rounded-2xl p-4 text-center",
                children=[
                    html.H4("🧾 Commandes", className="text-gray-500 text-sm"),
                    html.H2(f"{int(summary.total_orders_global or 0):,}", className="text-2xl font-bold text-blue-600"),
                ],
            ),
            html.Div(
                className="bg-white shadow rounded-2xl p-4 text-center",
                children=[
                    html.H4("👥 Clients uniques", className="text-gray-500 text-sm"),
                    html.H2(f"{int(summary.total_customers_global or 0):,}", className="text-2xl font-bold text-purple-600"),
                ],
            ),
            html.Div(
                className="bg-white shadow rounded-2xl p-4 text-center",
                children=[
                    html.H4("🛒 Panier moyen", className="text-gray-500 text-sm"),
                    html.H2(f"{summary.avg_order_value_global:,.2f} €", className="text-2xl font-bold text-orange-500"),
                ],
            ),
        ]

    # === Graphiques ===
    fig_stores = None
    fig_items = None

    if not stores.empty:
        fig_stores = px.bar(
            stores.sort_values("total_revenue", ascending=False).head(5),
            x="store_name",
            y="total_revenue",
            color="store_name",
            title="🏬 Top 5 Magasins par Chiffre d’Affaires",
            labels={"store_name": "Magasin", "total_revenue": "Chiffre d’affaires (€)"},
        )

    if not items.empty:
        fig_items = px.bar(
            items.sort_values("total_revenue", ascending=False).head(5),
            x="menu_item_name",
            y="total_revenue",
            color="category",
            title="🍱 Top 5 Produits par Chiffre d’Affaires",
            labels={"menu_item_name": "Produit", "total_revenue": "Chiffre d’affaires (€)", "category": "Catégorie"},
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
                children="Délice’Go Dashboard v10.8.4 • Données consolidées en temps réel",
            ),
        ],
    )
