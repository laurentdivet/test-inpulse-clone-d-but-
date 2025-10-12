#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Dashboard : Vue d’ensemble - Inpulse-AI Clone (v1.1 enrichie)
------------------------------------------------------------
Affiche les indicateurs globaux du business :
 - KPIs : CA total, marge, taux de marge
 - Top 5 produits (bar chart)
 - Top 5 fournisseurs (pie chart)
 - Évolution CA réel vs prévisionné (line chart)
 - Évolution globale des ventes (bar chart top 20 produits)
 - Tableau de synthèse (dashboard_global)
============================================================
"""

import os
import requests
import pandas as pd
import plotly.express as px
from dash import html, dcc, dash_table
from dash.dependencies import Input, Output

# ============================================================
# 🔧 Configuration
# ============================================================
API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
DASHBOARD_API = f"{API_BASE}/api/dashboard"
TIMEOUT = 8  # secondes max par requête HTTP


# ============================================================
# 🧩 Fonctions utilitaires
# ============================================================
def _safe_get(url: str):
    """Effectue un appel HTTP sécurisé avec gestion d’erreur JSON."""
    try:
        r = requests.get(url, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"__error__": str(e)}


def _fmt_number(x, decimals=0):
    """Format numérique lisible pour affichage (avec espace pour milliers)."""
    try:
        if x is None:
            return "—"
        if decimals == 0:
            return f"{float(x):,.0f}".replace(",", " ")
        return f"{float(x):,.{decimals}f}".replace(",", " ")
    except Exception:
        return str(x)


def _kpi_card(title: str, value: str, color: str):
    """Carte KPI stylisée pour le haut du dashboard."""
    return html.Div(
        [
            html.H4(title, style={"color": "#555", "fontWeight": "bold", "margin": 0}),
            html.H2(value, style={"color": color, "marginTop": "6px", "marginBottom": 0}),
        ],
        className="bg-white shadow-md rounded-xl p-4 text-center",
    )


def _empty_fig(title: str):
    """Renvoie une figure vide pour affichage fallback."""
    fig = px.scatter(title=title)
    fig.update_layout(template="plotly_white", title_x=0.5, height=380)
    return fig


# ============================================================
# 🚀 Layout principal
# ============================================================
def layout(app):
    app.layout = html.Div(
        [
            html.H1(
                "📊 Vue d’ensemble du Dashboard",
                style={
                    "textAlign": "center",
                    "marginTop": "24px",
                    "fontWeight": "bold",
                },
            ),

            # --- Contrôles ---
            html.Div(
                [
                    html.Button(
                        "🔁 Actualiser",
                        id="overview-refresh",
                        n_clicks=0,
                        className="p-2 bg-blue-600 text-white rounded",
                    ),
                    dcc.Interval(
                        id="overview-interval",
                        interval=90_000,
                        n_intervals=0,
                    ),
                    html.Span(
                        id="overview-last-update",
                        style={"marginLeft": "12px", "color": "#555"},
                    ),
                ],
                style={
                    "display": "flex",
                    "gap": "12px",
                    "justifyContent": "center",
                    "margin": "12px 0",
                },
            ),

            # --- KPI Cards ---
            dcc.Loading(
                id="overview-kpi-loading",
                type="circle",
                children=html.Div(id="overview-kpis"),
            ),

            # --- Graphiques principaux ---
            dcc.Loading(
                type="circle",
                children=html.Div(
                    [
                        html.Div(
                            [
                                dcc.Graph(
                                    id="overview-top-products",
                                    style={"flex": "1", "minWidth": "320px"},
                                ),
                                dcc.Graph(
                                    id="overview-top-suppliers",
                                    style={"flex": "1", "minWidth": "320px"},
                                ),
                            ],
                            style={
                                "display": "flex",
                                "flexWrap": "wrap",
                                "gap": "20px",
                                "justifyContent": "center",
                            },
                        ),

                        # ✅ Nouveau graphique : CA Réel vs Prévisionné
                        dcc.Graph(
                            id="overview-forecast-trend",
                            style={"marginTop": "30px"},
                        ),

                        # Graphique global Top 20
                        dcc.Graph(
                            id="overview-global-trend",
                            style={"marginTop": "30px"},
                        ),
                    ],
                    style={
                        "maxWidth": "1200px",
                        "margin": "20px auto",
                        "padding": "20px",
                        "backgroundColor": "#f9fafb",
                        "borderRadius": "12px",
                        "boxShadow": "0 2px 10px rgba(0,0,0,0.08)",
                    },
                ),
            ),

            # --- Tableau global ---
            dcc.Loading(
                type="circle",
                children=html.Div(
                    [
                        html.H3(
                            "📋 Détails des ventes par produit",
                            style={"textAlign": "center"},
                        ),
                        dash_table.DataTable(
                            id="overview-table",
                            page_size=10,
                            sort_action="native",
                            filter_action="native",
                            style_table={
                                "margin": "20px auto",
                                "overflowX": "auto",
                                "maxWidth": "1100px",
                            },
                            style_cell={
                                "textAlign": "center",
                                "padding": "8px",
                            },
                            style_header={
                                "backgroundColor": "#2563eb",
                                "color": "white",
                                "fontWeight": "bold",
                            },
                        ),
                    ],
                    style={"marginBottom": "40px"},
                ),
            ),
        ],
        style={
            "fontFamily": "system-ui, sans-serif",
            "backgroundColor": "#fff",
            "minHeight": "100vh",
        },
    )

    # ============================================================
    # 🧠 Callbacks dynamiques
    # ============================================================
    @app.callback(
        Output("overview-kpis", "children"),
        Output("overview-top-products", "figure"),
        Output("overview-top-suppliers", "figure"),
        Output("overview-forecast-trend", "figure"),
        Output("overview-global-trend", "figure"),
        Output("overview-table", "data"),
        Output("overview-table", "columns"),
        Output("overview-last-update", "children"),
        Input("overview-interval", "n_intervals"),
        Input("overview-refresh", "n_clicks"),
        prevent_initial_call=False,
    )
    def update_dashboard(_tick, _click):
        # --- Appels API
        overview = _safe_get(f"{DASHBOARD_API}/overview")
        products = _safe_get(f"{DASHBOARD_API}/products/top5")
        suppliers = _safe_get(f"{DASHBOARD_API}/suppliers/top5")
        margins = _safe_get(f"{DASHBOARD_API}/margins")
        trend = _safe_get(f"{DASHBOARD_API}/trend")

        # --- Vérification des erreurs
        for name, data in {
            "overview": overview,
            "products": products,
            "suppliers": suppliers,
            "margins": margins,
            "trend": trend,
        }.items():
            if "__error__" in data:
                err = data["__error__"]
                return (
                    [html.Div(f"Erreur API ({name}) : {err}", style={"color": "red"})],
                    _empty_fig("Erreur API"),
                    _empty_fig("Erreur API"),
                    _empty_fig("Erreur API"),
                    _empty_fig("Erreur API"),
                    [],
                    [],
                    "⚠️ Erreur API",
                )

        # --- KPI Cards
        total_sales = overview.get("total_sales", 0.0)
        total_margin = overview.get("total_margin", 0.0)
        margin_rate = overview.get("margin_rate", 0.0)

        kpis = html.Div(
            [
                _kpi_card("Chiffre d'affaires total (€)", _fmt_number(total_sales, 0), "#2563eb"),
                _kpi_card("Marge totale (€)", _fmt_number(total_margin, 0), "#059669"),
                _kpi_card("Taux de marge (%)", _fmt_number(margin_rate, 1), "#9333ea"),
            ],
            className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl mx-auto my-6",
        )

        # --- Top Produits
        df_prod = pd.DataFrame(products.get("products", []))
        fig_prod = _empty_fig("Aucun produit disponible") if df_prod.empty else px.bar(
            df_prod,
            x="product_name",
            y="total_sales",
            text_auto=".0f",
            color="total_sales",
            title="Top 5 Produits par Chiffre d’Affaires",
            color_continuous_scale="Blues",
            labels={"product_name": "Produit", "total_sales": "Ventes (€)"},
        ).update_layout(template="plotly_white", title_x=0.5, height=400)

        # --- Top Fournisseurs
        df_supp = pd.DataFrame(suppliers.get("suppliers", []))
        fig_supp = _empty_fig("Aucun fournisseur disponible") if df_supp.empty else px.pie(
            df_supp,
            names="supplier_name",
            values="total_sales",
            title="Top 5 Fournisseurs (CA total)",
            hole=0.4,
        ).update_layout(template="plotly_white", title_x=0.5, height=400)

        # ✅ Évolution CA Réel vs Prévisionné (nouveau)
        df_trend = pd.DataFrame(trend.get("trend", []))
        if not df_trend.empty and {"trend_date", "real_revenue", "predicted_revenue"}.issubset(df_trend.columns):
            fig_forecast = px.line(
                df_trend,
                x="trend_date",
                y=["real_revenue", "predicted_revenue"],
                markers=True,
                title="📅 CA Réel vs Prévisionné (30 derniers jours)",
                labels={"trend_date": "Date", "value": "Chiffre d'affaires (€)", "variable": "Type"},
            )
            fig_forecast.update_layout(template="plotly_white", title_x=0.5, height=480)
        else:
            fig_forecast = _empty_fig("Aucune donnée de tendance disponible")

        # --- Vue globale (margins)
        df_global = pd.DataFrame(margins.get("margins", []))
        if df_global.empty:
            fig_global = _empty_fig("Aucune donnée disponible")
            table_data, table_cols = [], []
        else:
            df_top = df_global.sort_values("total_sales", ascending=False).head(20)
            fig_global = px.bar(
                df_top,
                x="product_name",
                y="total_sales",
                color="store_id",
                text_auto=".0f",
                title="CA par produit et par magasin (Top 20)",
                labels={"product_name": "Produit", "total_sales": "Ventes (€)", "store_id": "Magasin"},
            )
            fig_global.update_layout(template="plotly_white", title_x=0.5, height=520)

            # --- Tableau
            cols = [{"name": c.replace("_", " ").title(), "id": c} for c in df_global.columns]
            table_data = df_global.to_dict("records")
            table_cols = cols

        return (
            kpis,
            fig_prod,
            fig_supp,
            fig_forecast,
            fig_global,
            table_data,
            table_cols,
            "Dernière mise à jour : maintenant",
        )
