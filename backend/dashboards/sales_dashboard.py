#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📈 Dashboard : Ventes & Prévisions – Inpulse-AI Clone (Phase 9.15 stable)
------------------------------------------------------------
Version alignée avec dashboard_overview :
 - KPIs (CA total prédit, quantité totale, dernière date)
 - Graphique des Top produits (CA prédit)
 - Tableau des prévisions (Top 100)
 - Rafraîchissement manuel uniquement (pas d’auto-refresh)
 - Layout fixé une seule fois via register_layout(app)
============================================================
"""

import os
from typing import Any, Dict, Tuple
import requests
import pandas as pd
import plotly.express as px
from dash import html, dcc, dash_table
from dash.dependencies import Input, Output

# ============================================================
# 🔧 Configuration
# ============================================================
API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
FORECASTS_API = f"{API_BASE}/api/forecasts"
TIMEOUT = 8  # secondes


# ============================================================
# 🧩 Fonctions utilitaires
# ============================================================
def _safe_get(url: str) -> Dict[str, Any]:
    try:
        r = requests.get(url, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"__error__": f"{e.__class__.__name__}: {e}"}


def _kpi_card(title: str, value: str, color: str) -> html.Div:
    return html.Div(
        [
            html.H4(title, style={"color": "#555", "fontWeight": "bold", "margin": 0}),
            html.H2(value, style={"color": color, "marginTop": "6px", "marginBottom": 0}),
        ],
        style={
            "background": "white",
            "boxShadow": "0 2px 8px rgba(0,0,0,0.08)",
            "borderRadius": "12px",
            "padding": "14px",
            "textAlign": "center",
        },
    )


def _empty_fig(title: str):
    fig = px.scatter(title=title)
    fig.update_layout(template="plotly_white", title_x=0.5, height=380)
    return fig


def _fmt_number(x: Any, decimals: int = 0) -> str:
    try:
        if x is None:
            return "—"
        x = float(x)
        fmt = f"{{:,.{decimals}f}}".replace(",", " ")
        return fmt.format(x)
    except Exception:
        return str(x)


# ============================================================
# 🧱 Layout (structure visuelle)
# ============================================================
def layout_content():
    """Composants du Dashboard (contrôles + graphiques + tableau)."""
    return [
        html.Div(
            [
                # --- Bouton de rafraîchissement manuel ---
                html.Button(
                    "🔁 Actualiser les données",
                    id="sales-refresh",
                    n_clicks=0,
                    style={
                        "padding": "8px 14px",
                        "background": "#2563eb",
                        "color": "white",
                        "border": "none",
                        "borderRadius": "8px",
                        "cursor": "pointer",
                    },
                ),
                html.Span(id="sales-last-update", style={"marginLeft": "12px", "color": "#555"}),
            ],
            style={
                "display": "flex",
                "justifyContent": "center",
                "alignItems": "center",
                "gap": "12px",
                "margin": "12px 0",
            },
        ),

        dcc.Loading(
            id="sales-kpi-loading",
            type="circle",
            children=html.Div(id="sales-kpis"),
        ),

        dcc.Loading(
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

        dcc.Loading(
            type="circle",
            children=html.Div(
                [
                    html.H3("📋 Détails des prévisions (Top 100)", style={"textAlign": "center"}),
                    dash_table.DataTable(
                        id="sales-table",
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
                            "fontSize": "13px",
                        },
                        style_header={
                            "backgroundColor": "#2563eb",
                            "color": "white",
                            "fontWeight": "bold",
                        },
                        data=[],
                        columns=[],
                    ),
                ],
                style={"marginBottom": "40px"},
            ),
        ),
    ]


def _initial_placeholders():
    """État visuel initial avant tout clic."""
    kpis = html.Div(
        [
            _kpi_card("CA total prédit (€)", "—", "#2563eb"),
            _kpi_card("Quantité totale", "—", "#059669"),
            _kpi_card("Dernière date", "—", "#9333ea"),
        ],
        style={
            "display": "grid",
            "gridTemplateColumns": "repeat(auto-fit,minmax(220px,1fr))",
            "gap": "16px",
            "maxWidth": "1000px",
            "margin": "16px auto",
        },
    )
    return (
        kpis,
        _empty_fig("Top produits (CA prédit)"),
        [],
        [],
        "Clique sur « Actualiser les données » pour charger le dashboard ⏵",
    )


# ============================================================
# 🔄 Callbacks
# ============================================================
def register_callbacks(app):
    @app.callback(
        Output("sales-kpis", "children"),
        Output("sales-graph", "figure"),
        Output("sales-table", "data"),
        Output("sales-table", "columns"),
        Output("sales-last-update", "children"),
        Input("sales-refresh", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_sales(_):
        """Met à jour les données du dashboard depuis l’API /api/forecasts."""
        stats = _safe_get(f"{FORECASTS_API}/stats")
        latest = _safe_get(f"{FORECASTS_API}/latest")

        # Erreurs globales
        for name, payload in {"stats": stats, "latest": latest}.items():
            if "__error__" in payload:
                msg = payload["__error__"]
                err = [html.Div(f"Erreur {name}: {msg}", style={"color": "red"})]
                return err, _empty_fig("Erreur chargement données"), [], [], "⚠️ Erreur API"

        # KPI cards
        if not stats or stats.get("total_rows", 0) == 0:
            kpis = [html.Div("Aucune donnée de prévision disponible.", style={"textAlign": "center"})]
            return kpis, _empty_fig("Aucune donnée"), [], [], "—"

        kpis = html.Div(
            [
                _kpi_card("CA total prédit (€)", _fmt_number(stats.get("total_predicted_revenue", 0)), "#2563eb"),
                _kpi_card("Quantité totale", _fmt_number(stats.get("total_predicted_qty", 0)), "#059669"),
                _kpi_card("Dernière date", stats.get("last_forecast_date") or "—", "#9333ea"),
            ],
            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit,minmax(220px,1fr))",
                "gap": "16px",
                "maxWidth": "1000px",
                "margin": "16px auto",
            },
        )

        # Graphique
        df = pd.DataFrame(latest.get("forecasts", []))
        if df.empty:
            return kpis, _empty_fig("Aucune donnée disponible"), [], [], "—"

        df["predicted_revenue"] = pd.to_numeric(df.get("predicted_revenue", 0), errors="coerce").fillna(0)
        df["predicted_qty"] = pd.to_numeric(df.get("predicted_qty", 0), errors="coerce").fillna(0)
        df["menu_item_id"] = df.get("menu_item_id", "N/A").astype(str)
        df["store_id"] = df.get("store_id", "N/A").astype(str)

        agg = (
            df.groupby(["menu_item_id", "store_id"], as_index=False)["predicted_revenue"]
              .sum()
              .sort_values("predicted_revenue", ascending=False)
              .head(20)
        )

        if agg.empty:
            fig = _empty_fig("Pas de données de prévision")
        else:
            fig = px.bar(
                agg,
                x="menu_item_id",
                y="predicted_revenue",
                color="store_id",
                text_auto=".0f",
                title=f"Top 20 produits par CA prédit — Date : {latest.get('forecast_date', '')}",
                labels={
                    "menu_item_id": "Produit (ID)",
                    "predicted_revenue": "CA prédit (€)",
                    "store_id": "Magasin (ID)",
                },
            ).update_layout(template="plotly_white", title_x=0.5, height=520)

        # Tableau
        show_cols = ["forecast_date", "store_id", "menu_item_id", "predicted_qty", "predicted_revenue", "model_version"]
        safe_cols = [c for c in show_cols if c in df.columns]
        df_table = df[safe_cols].copy().sort_values("predicted_revenue", ascending=False).head(100)

        if "predicted_qty" in df_table.columns:
            df_table["predicted_qty"] = df_table["predicted_qty"].map(lambda x: f"{x:.0f}" if pd.notnull(x) else "")
        if "predicted_revenue" in df_table.columns:
            df_table["predicted_revenue"] = df_table["predicted_revenue"].map(lambda x: f"{x:.0f}" if pd.notnull(x) else "")

        columns = [{"name": c.replace("_", " ").title(), "id": c} for c in df_table.columns]

        return (
            kpis,
            fig,
            df_table.to_dict("records"),
            columns,
            f"Dernière mise à jour : {latest.get('forecast_date', stats.get('last_forecast_date', '—'))}",
        )


# ============================================================
# 🔗 Intégration avec main.py
# ============================================================
def register_layout(app):
    """
    Fonction appelée depuis main.py
    - fixe le layout unique
    - enregistre les callbacks
    """
    app.layout = html.Div(layout_content())
    register_callbacks(app)


# Compat descendante
def layout(app):
    register_layout(app)
