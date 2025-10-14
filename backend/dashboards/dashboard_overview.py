#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Dashboard Overview – Inpulse-AI Clone (Phase 9.15.5 stable)
------------------------------------------------------------
- Layout unifié avec sidebar + header (template Inpulse)
- Layout fixé une seule fois via register_layout(app)
- Actualisation manuelle via le bouton 🔁
- UI Fidelity : KPI cards avec classe CSS .kpi-card
============================================================
"""

import os
from typing import Any, Dict, Tuple

import requests
import pandas as pd
import plotly.express as px
from dash import html, dcc, dash_table
from dash.dependencies import Input, Output

# 🔗 Template unifié (sidebar + header + container)
from backend.dashboards.utils.template import apply_base_template

# ============================================================
# 🔧 Configuration
# ============================================================
API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
DASHBOARD_API = f"{API_BASE}/api/internal/dashboard"
TIMEOUT = 8  # secondes


# ============================================================
# 🧩 Utilitaires
# ============================================================
def _safe_get(url: str) -> Dict[str, Any]:
    try:
        r = requests.get(url, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"__error__": f"{e.__class__.__name__}: {e}"}


def _fmt_number(x: Any, decimals: int = 0) -> str:
    try:
        if x is None:
            return "—"
        x = float(x)
        fmt = f"{{:,.{decimals}f}}".replace(",", " ")
        return fmt.format(x)
    except Exception:
        return str(x)


def _kpi_card(title: str, value: str, color: str) -> html.Div:
    """KPI card avec classe CSS pour bénéficier du style global."""
    return html.Div(
        [
            html.H4(title, style={"color": "#555", "fontWeight": "bold", "margin": 0}),
            html.H2(value, style={"color": color, "marginTop": "6px", "marginBottom": 0}),
        ],
        className="kpi-card",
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


def _has_error(*payloads: Dict[str, Any]) -> str | None:
    for p in payloads:
        if isinstance(p, dict) and "__error__" in p:
            return p["__error__"]
    return None


# ============================================================
# 🧱 Contenu spécifique au dashboard
# ============================================================
def layout_content() -> html.Div:
    """Contenu central (injecté dans le template unifié)."""
    return html.Div(
        [
            # Contrôles (refresh)
            html.Div(
                [
                    html.Button(
                        "🔁 Actualiser les données",
                        id="overview-refresh",
                        n_clicks=0,
                        style={
                            "padding": "8px 14px",
                            "background": "#2563eb",
                            "color": "white",
                            "border": "none",
                            "borderRadius": "8px",
                            "cursor": "pointer",
                            "fontWeight": 600,
                        },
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
                    "alignItems": "center",
                    "margin": "12px 0",
                },
            ),

            # KPI Cards
            dcc.Loading(id="overview-kpi-loading", type="circle", children=html.Div(id="overview-kpis")),

            # Graphiques principaux
            dcc.Loading(
                type="circle",
                children=html.Div(
                    [
                        html.Div(
                            [
                                dcc.Graph(id="overview-top-products", style={"flex": "1", "minWidth": "320px"}),
                                dcc.Graph(id="overview-top-suppliers", style={"flex": "1", "minWidth": "320px"}),
                            ],
                            style={
                                "display": "flex",
                                "flexWrap": "wrap",
                                "gap": "20px",
                                "justifyContent": "center",
                            },
                        ),
                        dcc.Graph(id="overview-forecast-trend", style={"marginTop": "30px"}),
                        dcc.Graph(id="overview-global-trend", style={"marginTop": "30px"}),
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

            # Tableau global
            dcc.Loading(
                type="circle",
                children=html.Div(
                    [
                        html.H3("📋 Détails des ventes par produit", style={"textAlign": "center"}),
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
                            style_cell={"textAlign": "center", "padding": "8px", "fontSize": "13px"},
                            style_header={"backgroundColor": "#2563eb", "color": "white", "fontWeight": "bold"},
                        ),
                    ],
                    style={"marginBottom": "40px"},
                ),
            ),
        ],
        className="dashboard-content",
    )


# ============================================================
# 🧠 Callbacks
# ============================================================
def register_callbacks(app):
    """Déclare les callbacks du dashboard."""
    @app.callback(
        Output("overview-kpis", "children"),
        Output("overview-top-products", "figure"),
        Output("overview-top-suppliers", "figure"),
        Output("overview-forecast-trend", "figure"),
        Output("overview-global-trend", "figure"),
        Output("overview-table", "data"),
        Output("overview-table", "columns"),
        Output("overview-last-update", "children"),
        Input("overview-refresh", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_dashboard(_click) -> Tuple[Any, ...]:
        overview = _safe_get(f"{DASHBOARD_API}/overview")
        products = _safe_get(f"{DASHBOARD_API}/products/top5")
        suppliers = _safe_get(f"{DASHBOARD_API}/suppliers/top5")
        margins = _safe_get(f"{DASHBOARD_API}/margins")
        trend = _safe_get(f"{DASHBOARD_API}/trend")

        err = _has_error(overview, products, suppliers, margins, trend)
        if err:
            msg = f"Erreur API : {err}"
            return (
                [html.Div(msg, style={"color": "red", "textAlign": "center"})],
                *[_empty_fig("Erreur API")] * 4,
                [],
                [],
                "⚠️ Erreur API",
            )

        # === KPI Cards ===
        kpis = html.Div(
            [
                _kpi_card("CA total (€)", _fmt_number(overview.get("total_sales", 0)), "#2563eb"),
                _kpi_card("Marge totale (€)", _fmt_number(overview.get("total_margin", 0)), "#059669"),
                _kpi_card("Taux de marge (%)", _fmt_number(overview.get("margin_rate", 1)), "#9333ea"),
            ],
            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit,minmax(220px,1fr))",
                "gap": "16px",
                "maxWidth": "1000px",
                "margin": "16px auto",
            },
        )

        # === Graphiques ===
        def _fig_if(df, cond, fig):
            return fig if cond else _empty_fig("Aucune donnée")

        df_prod = pd.DataFrame(products.get("products", []))
        fig_prod = _fig_if(
            df_prod,
            not df_prod.empty and {"product_name", "total_sales"} <= set(df_prod.columns),
            px.bar(
                df_prod,
                x="product_name",
                y="total_sales",
                text_auto=".0f",
                color="total_sales",
                color_continuous_scale="Blues",
                title="Top 5 Produits par Chiffre d’Affaires",
                labels={"product_name": "Produit", "total_sales": "Ventes (€)"},
            ).update_layout(template="plotly_white", title_x=0.5, height=400),
        )

        df_supp = pd.DataFrame(suppliers.get("suppliers", []))
        fig_supp = _fig_if(
            df_supp,
            not df_supp.empty and {"supplier_name", "total_sales"} <= set(df_supp.columns),
            px.pie(
                df_supp,
                names="supplier_name",
                values="total_sales",
                title="Top 5 Fournisseurs (CA total)",
                hole=0.4,
            ).update_layout(template="plotly_white", title_x=0.5, height=400),
        )

        df_trend = pd.DataFrame(trend.get("trend", []))
        fig_forecast = _empty_fig("Aucune tendance disponible")
        if not df_trend.empty and {"trend_date", "real_revenue", "predicted_revenue"} <= set(df_trend.columns):
            df_trend["trend_date"] = pd.to_datetime(df_trend["trend_date"], errors="coerce")
            df_trend = df_trend.sort_values("trend_date")
            fig_forecast = px.line(
                df_trend,
                x="trend_date",
                y=["real_revenue", "predicted_revenue"],
                markers=True,
                title="📅 CA Réel vs Prévisionné (30 derniers jours)",
                labels={"trend_date": "Date", "value": "CA (€)", "variable": "Type"},
            ).update_layout(template="plotly_white", title_x=0.5, height=480, legend_title_text="")

        df_global = pd.DataFrame(margins.get("margins", []))
        fig_global = _empty_fig("Aucune donnée disponible")
        table_data, table_cols = [], []
        if not df_global.empty and "total_sales" in df_global.columns:
            df_top = df_global.sort_values("total_sales", ascending=False).head(20)
            fig_global = px.bar(
                df_top,
                x="product_name",
                y="total_sales",
                color="store_id" if "store_id" in df_top.columns else None,
                text_auto=".0f",
                title="CA par produit et magasin (Top 20)",
                labels={"product_name": "Produit", "total_sales": "Ventes (€)", "store_id": "Magasin"},
            ).update_layout(template="plotly_white", title_x=0.5, height=520)
            table_cols = [{"name": c.replace("_", " ").title(), "id": c} for c in df_global.columns]
            table_data = df_global.to_dict("records")

        return (
            kpis,
            fig_prod,
            fig_supp,
            fig_forecast,
            fig_global,
            table_data,
            table_cols,
            "Dernière mise à jour : à l’instant ✅",
        )


# ============================================================
# 🔗 Intégration avec main.py (template + callbacks)
# ============================================================
def register_layout(app):
    """
    Fixe le layout une seule fois en l’enveloppant avec le template unifié
    (sidebar + header), puis enregistre les callbacks.
    """
    app.layout = apply_base_template(
        content=layout_content(),
        title="📊 Overview",
        subtitle="Vue globale (CA, marges, tendances)",
    )
    register_callbacks(app)


# Compat descendante
def layout(app):
    register_layout(app)
