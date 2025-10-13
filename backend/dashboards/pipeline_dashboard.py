#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
⚙️ Dashboard : Monitoring du pipeline – Inpulse-AI Clone (Phase 9.15 stable)
------------------------------------------------------------
Version unifiée (sans auto-refresh) :
 - KPIs (total runs, taux de succès, durée moyenne, dernier échec)
 - Graphique des durées par exécution
 - Tableau des runs
 - Rafraîchissement manuel uniquement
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
PIPELINE_API = f"{API_BASE}/api/pipeline"
TIMEOUT = 8  # secondes


# ============================================================
# 🧩 Helpers
# ============================================================
def _safe_get(url: str) -> Dict[str, Any]:
    """Appel HTTP GET sécurisé avec gestion d’erreurs."""
    try:
        r = requests.get(url, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"__error__": f"{e.__class__.__name__}: {e}"}


def _kpi_card(title: str, value: str, color: str) -> html.Div:
    """Carte KPI stylisée."""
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
    """Graphique vide (placeholder)."""
    fig = px.scatter(title=title)
    fig.update_layout(template="plotly_white", title_x=0.5, height=380)
    return fig


def _fmt_number(x: Any, decimals: int = 0) -> str:
    """Format lisible pour les nombres."""
    try:
        if x is None:
            return "—"
        x = float(x)
        fmt = f"{{:,.{decimals}f}}".replace(",", " ")
        return fmt.format(x)
    except Exception:
        return str(x)


# ============================================================
# 🧱 Layout
# ============================================================
def layout_content():
    """Contenu principal du dashboard pipeline."""
    return [
        html.Div(
            [
                html.Button(
                    "🔁 Actualiser les données",
                    id="pipe-refresh",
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
                html.Span(id="pipe-last-update", style={"marginLeft": "12px", "color": "#555"}),
            ],
            style={
                "display": "flex",
                "gap": "12px",
                "justifyContent": "center",
                "alignItems": "center",
                "margin": "12px 0",
            },
        ),

        dcc.Loading(id="pipe-kpi-loading", type="circle", children=html.Div(id="pipe-kpis")),

        dcc.Loading(
            type="circle",
            children=html.Div(
                dcc.Graph(id="pipe-duration-graph"),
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
                    html.H3("📋 Détails des derniers runs", style={"textAlign": "center"}),
                    dash_table.DataTable(
                        id="pipe-table",
                        page_size=10,
                        sort_action="native",
                        filter_action="native",
                        style_table={"margin": "20px auto", "overflowX": "auto", "maxWidth": "1100px"},
                        style_cell={"textAlign": "center", "padding": "8px", "fontSize": "13px"},
                        style_header={"backgroundColor": "#2563eb", "color": "white", "fontWeight": "bold"},
                        style_data_conditional=[
                            {"if": {"filter_query": '{status} = "failed"'}, "color": "red", "fontWeight": "bold"},
                            {"if": {"filter_query": '{status} = "success"'}, "color": "green", "fontWeight": "bold"},
                        ],
                        data=[],
                        columns=[],
                    ),
                ],
                style={"marginBottom": "40px"},
            ),
        ),
    ]


def _initial_placeholders():
    """État initial avant premier clic."""
    kpis = html.Div(
        [
            _kpi_card("Total runs", "—", "#2563eb"),
            _kpi_card("Taux de succès (%)", "—", "#059669"),
            _kpi_card("Durée moyenne (s)", "—", "#9333ea"),
            _kpi_card("Dernier échec", "—", "#dc2626"),
        ],
        style={
            "display": "grid",
            "gridTemplateColumns": "repeat(auto-fit,minmax(220px,1fr))",
            "gap": "16px",
            "maxWidth": "1000px",
            "margin": "16px auto",
        },
    )
    return kpis, _empty_fig("Aucune exécution disponible"), [], [], "Clique sur « Actualiser les données » pour charger les runs ⏵"


# ============================================================
# 🔄 Callbacks
# ============================================================
def register_callbacks(app):
    @app.callback(
        Output("pipe-kpis", "children"),
        Output("pipe-duration-graph", "figure"),
        Output("pipe-table", "data"),
        Output("pipe-table", "columns"),
        Output("pipe-last-update", "children"),
        Input("pipe-refresh", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_pipeline_dashboard(_clicks) -> Tuple[Any, ...]:
        # 1️⃣ Appels API
        stats = _safe_get(f"{PIPELINE_API}/stats")
        runs = _safe_get(f"{PIPELINE_API}/")

        # Gestion erreurs
        for name, payload in {"stats": stats, "runs": runs}.items():
            if "__error__" in payload:
                msg = payload["__error__"]
                return (
                    [html.Div(f"Erreur {name}: {msg}", style={"color": "red"})],
                    _empty_fig("Erreur API"),
                    [],
                    [],
                    "⚠️ Erreur API",
                )

        # 2️⃣ KPI Cards
        total_runs = int(stats.get("total_runs") or 0)
        success_rate = float(stats.get("success_rate") or 0.0)
        avg_duration = float(stats.get("avg_duration_sec") or 0.0)
        last_failure = stats.get("last_failure") or "—"

        kpis = html.Div(
            [
                _kpi_card("Total runs", _fmt_number(total_runs), "#2563eb"),
                _kpi_card("Taux de succès (%)", _fmt_number(success_rate, 1), "#059669"),
                _kpi_card("Durée moyenne (s)", _fmt_number(avg_duration, 1), "#9333ea"),
                _kpi_card("Dernier échec", last_failure, "#dc2626"),
            ],
            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit,minmax(220px,1fr))",
                "gap": "16px",
                "maxWidth": "1000px",
                "margin": "16px auto",
            },
        )

        # 3️⃣ DataFrame des runs
        df = pd.DataFrame(runs.get("runs", []))
        if df.empty:
            return kpis, _empty_fig("Aucune exécution disponible"), [], [], "—"

        # Colonnes attendues
        expected = ["id", "run_type", "status", "triggered_by", "start_time", "end_time", "duration_sec"]
        for c in expected:
            if c not in df.columns:
                df[c] = None

        df["start_time"] = pd.to_datetime(df["start_time"], errors="coerce")
        df["end_time"] = pd.to_datetime(df["end_time"], errors="coerce")
        df = df.sort_values("start_time")

        # 4️⃣ Graphique
        fig = px.line(
            df,
            x="start_time",
            y="duration_sec",
            color="status",
            markers=True,
            title="⏱️ Durée des exécutions du pipeline (secondes)",
            labels={"start_time": "Début", "duration_sec": "Durée (s)", "status": "Statut"},
        )
        fig.update_layout(template="plotly_white", title_x=0.5, height=520)

        # 5️⃣ Tableau
        df = df.sort_values("start_time", ascending=False)
        df["start_time_fmt"] = df["start_time"].dt.strftime("%Y-%m-%d %H:%M:%S").fillna("—")
        df["end_time_fmt"] = df["end_time"].dt.strftime("%Y-%m-%d %H:%M:%S").fillna("—")
        df["duration_fmt"] = df["duration_sec"].map(lambda x: f"{x:.0f}" if pd.notnull(x) else "—")

        display_cols = {
            "id": "ID",
            "run_type": "Type",
            "status": "Statut",
            "triggered_by": "Déclenché par",
            "start_time_fmt": "Début",
            "end_time_fmt": "Fin",
            "duration_fmt": "Durée (s)",
        }

        table_data = df[list(display_cols.keys())].to_dict("records")
        columns = [{"name": v, "id": k} for k, v in display_cols.items()]

        return (
            kpis,
            fig,
            table_data,
            columns,
            f"Dernière mise à jour : maintenant ✅",
        )


# ============================================================
# 🔗 Intégration FastAPI/Dash
# ============================================================
def register_layout(app):
    """Appelée par main.py pour initialiser le dashboard pipeline."""
    app.layout = html.Div(layout_content())
    register_callbacks(app)


# Compat descendante
def layout(app):
    register_layout(app)
