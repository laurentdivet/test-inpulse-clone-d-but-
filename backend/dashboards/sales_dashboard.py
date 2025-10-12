#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Dashboard : Ventes & Prévisions - Inpulse-AI Clone
------------------------------------------------------------
Consomme l'API REST :
 - GET {API_BASE}/api/forecasts/stats
 - GET {API_BASE}/api/forecasts/latest

Fonctionnalités :
 - KPIs (CA total prédit, quantité totale, dernière date)
 - Bar chart des top produits (CA prédit)
 - Tableau des lignes de prévision (Top 100)
 - Auto-refresh 60s + bouton Actualiser
 - Tolérance aux données nulles (menu_item_id / predicted_revenue)
============================================================
"""

import os
import requests
import pandas as pd
import plotly.express as px
from dash import html, dcc, dash_table
from dash.dependencies import Input, Output

API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
FORECASTS_API = f"{API_BASE}/api/forecasts"
TIMEOUT = 7  # secondes


# --------------------------
# Helpers
# --------------------------
def _safe_get(url: str, params: dict | None = None):
    try:
        r = requests.get(url, params=params, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"__error__": str(e)}

def _kpi_card(title: str, value: str, color: str):
    return html.Div(
        [
            html.H3(title, className="font-bold"),
            html.H2(value, style={"color": color})
        ],
        className="bg-white shadow-md rounded-xl p-4 text-center"
    )


# --------------------------
# Layout + Callbacks
# --------------------------
def layout(app):
    """
    Initialise le layout + callbacks du dashboard 'sales'.
    """
    app.layout = html.Div(
        [
            html.H1(
                "📈 Prévisions de ventes",
                style={"textAlign": "center", "marginTop": "24px", "fontWeight": "bold"},
            ),

            # Contrôles
            html.Div(
                [
                    html.Button(
                        "🔄 Actualiser",
                        id="sales-refresh",
                        n_clicks=0,
                        className="p-2 bg-blue-600 text-white rounded"
                    ),
                    dcc.Interval(id="sales-interval", interval=60_000, n_intervals=0),
                    html.Span(id="sales-last-update", style={"marginLeft": "12px", "color": "#555"}),
                ],
                style={"display": "flex", "gap": "12px", "justifyContent": "center", "margin": "12px 0"}
            ),

            # KPI cards
            dcc.Loading(
                id="sales-kpi-loading",
                type="circle",
                children=html.Div(id="sales-kpis"),
            ),

            # Graph
            dcc.Loading(
                id="sales-graph-loading",
                type="circle",
                children=html.Div(
                    dcc.Graph(id="sales-graph"),
                    style={
                        "maxWidth": "1100px",
                        "margin": "20px auto",
                        "padding": "20px",
                        "backgroundColor": "#f9fafb",
                        "borderRadius": "12px",
                        "boxShadow": "0 2px 10px rgba(0,0,0,0.08)",
                    },
                ),
            ),

            # Tableau
            dcc.Loading(
                id="sales-table-loading",
                type="circle",
                children=html.Div(
                    [
                        html.H3("📋 Détails des prévisions (Top 100)", style={"textAlign": "center"}),
                        dash_table.DataTable(
                            id="sales-table",
                            page_size=10,
                            sort_action="native",
                            filter_action="native",
                            style_table={"margin": "20px auto", "overflowX": "auto", "maxWidth": "1100px"},
                            style_cell={"textAlign": "center", "padding": "8px"},
                            style_header={"backgroundColor": "#2563eb", "color": "white", "fontWeight": "bold"},
                        ),
                    ],
                    style={"marginBottom": "40px"},
                ),
            ),
        ],
        style={"fontFamily": "system-ui, sans-serif", "backgroundColor": "#fff", "minHeight": "100vh"},
    )

    # ============================
    # Callbacks (refresh + update)
    # ============================
    @app.callback(
        Output("sales-kpis", "children"),
        Output("sales-graph", "figure"),
        Output("sales-table", "data"),
        Output("sales-table", "columns"),
        Output("sales-last-update", "children"),
        Input("sales-interval", "n_intervals"),
        Input("sales-refresh", "n_clicks"),
        prevent_initial_call=False,
    )
    def update_sales_dashboard(_tick, _clicks):
        # 1) Appels API
        stats = _safe_get(f"{FORECASTS_API}/stats")
        latest = _safe_get(f"{FORECASTS_API}/latest")

        # Gestion erreurs
        if "__error__" in stats:
            err = stats["__error__"]
            kpis_children = [html.Div(f"Erreur stats: {err}", style={"color": "red"})]
            fig = px.scatter(title="Erreur chargement données")
            return kpis_children, fig, [], [], "⚠️ Erreur API"
        if "__error__" in latest:
            err = latest["__error__"]
            kpis_children = [html.Div(f"Erreur latest: {err}", style={"color": "red"})]
            fig = px.scatter(title="Erreur chargement données")
            return kpis_children, fig, [], [], "⚠️ Erreur API"

        # 2) KPIs
        if not stats or stats.get("total_rows", 0) == 0:
            kpis_children = [html.Div("Aucune donnée de prévision disponible.", style={"textAlign": "center"})]
            fig = px.scatter(title="Aucune donnée")
            return kpis_children, fig, [], [], "—"

        kpis_children = html.Div(
            [
                _kpi_card("CA total prédit (€)", f"{stats.get('total_predicted_revenue', 0.0):.0f}", "#2563eb"),
                _kpi_card("Quantité totale", f"{stats.get('total_predicted_qty', 0.0):.0f}", "#059669"),
                _kpi_card("Dernière date", stats.get("last_forecast_date") or "—", "#9333ea"),
            ],
            className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl mx-auto my-6",
        )

        # 3) Dataframe pour graphiques & table
        df = pd.DataFrame(latest.get("forecasts", []))

        if df.empty:
            fig = px.scatter(title="Aucune donnée pour la dernière date")
            return kpis_children, fig, [], [], f"Dernière mise à jour : {stats.get('last_forecast_date', '—')}"

        # Normalisation des colonnes attendues
        expected_cols = [
            "id", "store_id", "menu_item_id", "forecast_date",
            "predicted_qty", "predicted_revenue", "model_version", "created_at", "updated_at"
        ]
        for col in expected_cols:
            if col not in df.columns:
                df[col] = None

        # Convertit les champs numériques et gère les NaN
        df["predicted_qty"] = pd.to_numeric(df["predicted_qty"], errors="coerce").fillna(0.0)
        df["predicted_revenue"] = pd.to_numeric(df["predicted_revenue"], errors="coerce").fillna(0.0)

        # menu_item_id / store_id : remplace NaN/None par libellé lisible
        df["menu_item_id"] = df["menu_item_id"].fillna("N/A").astype(str)
        df["store_id"] = df["store_id"].fillna("N/A").astype(str)

        # 4) Graphique : Top 20 produits par CA prédit
        agg = (
            df.groupby(["menu_item_id", "store_id"], as_index=False)["predicted_revenue"]
              .sum()
              .sort_values("predicted_revenue", ascending=False)
              .head(20)
        )

        if agg.empty or (agg["predicted_revenue"].sum() == 0):
            fig = px.scatter(title="Pas de CA prédit non nul pour la dernière date")
        else:
            fig = px.bar(
                agg,
                x="menu_item_id",
                y="predicted_revenue",
                color="store_id",
                title=f"Top 20 produits par CA prédit — Date : {latest.get('forecast_date', '')}",
                labels={"menu_item_id": "Produit (ID)", "predicted_revenue": "CA prédit (€)", "store_id": "Magasin (ID)"},
                text_auto=".0f",
            )
            fig.update_layout(template="plotly_white", title_x=0.5, height=520, margin=dict(l=40, r=40, t=80, b=40))

        # 5) Tableau (Top 100 par CA)
        show_cols = ["forecast_date", "store_id", "menu_item_id", "predicted_qty", "predicted_revenue", "model_version"]
        safe_cols = [c for c in show_cols if c in df.columns]  # sécurité
        table_df = (
            df[safe_cols]
            .copy()
            .sort_values(["predicted_revenue"], ascending=False)
            .head(100)
        )

        # Formatage lisible
        if "predicted_qty" in table_df.columns:
            table_df["predicted_qty"] = table_df["predicted_qty"].map(lambda x: f"{x:.0f}" if pd.notnull(x) else "")
        if "predicted_revenue" in table_df.columns:
            table_df["predicted_revenue"] = table_df["predicted_revenue"].map(lambda x: f"{x:.0f}" if pd.notnull(x) else "")

        columns = [{"name": c.replace("_", " ").title(), "id": c} for c in table_df.columns]

        return (
            kpis_children,
            fig,
            table_df.to_dict("records"),
            columns,
            f"Dernière mise à jour : {latest.get('forecast_date', '—')}",
        )
