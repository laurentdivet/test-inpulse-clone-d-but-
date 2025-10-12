#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Dashboard : Monitoring du pipeline - Inpulse-AI Clone
------------------------------------------------------------
Consomme l'API REST :
 - GET {API_BASE}/api/pipeline/
 - GET {API_BASE}/api/pipeline/stats

Fonctionnalités :
 - KPIs (total runs, taux de succès, durée moyenne)
 - Courbe des durées par exécution (line chart)
 - Tableau des runs (statut, type, start/end, durée)
 - Auto-refresh 60s + bouton Actualiser
 - Tolérance aux données manquantes (NULL/vides)
============================================================
"""

import os
import requests
import pandas as pd
import plotly.express as px
from dash import html, dcc, dash_table
from dash.dependencies import Input, Output

API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
PIPELINE_API = f"{API_BASE}/api/pipeline"
TIMEOUT = 7  # s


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
    Initialise le layout + callbacks du dashboard 'pipeline'.
    """
    app.layout = html.Div(
        [
            html.H1(
                "⚙️ Monitoring du Pipeline",
                style={"textAlign": "center", "marginTop": "24px", "fontWeight": "bold"},
            ),

            # Contrôles
            html.Div(
                [
                    html.Button("🔁 Actualiser", id="pipe-refresh", n_clicks=0,
                                className="p-2 bg-blue-600 text-white rounded"),
                    dcc.Interval(id="pipe-interval", interval=60_000, n_intervals=0),
                    html.Span(id="pipe-last-update", style={"marginLeft": "12px", "color": "#555"}),
                ],
                style={"display": "flex", "gap": "12px", "justifyContent": "center", "margin": "12px 0"}
            ),

            # KPI cards
            dcc.Loading(
                id="pipe-kpi-loading",
                type="circle",
                children=html.Div(id="pipe-kpis"),
            ),

            # Graph durées
            dcc.Loading(
                id="pipe-graph-loading",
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

            # Tableau des runs
            dcc.Loading(
                id="pipe-table-loading",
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
                            style_cell={"textAlign": "center", "padding": "8px"},
                            style_header={"backgroundColor": "#2563eb", "color": "white", "fontWeight": "bold"},
                            style_data_conditional=[
                                {"if": {"filter_query": '{status} = "failed"'}, "color": "red", "fontWeight": "bold"},
                                {"if": {"filter_query": '{status} = "success"'}, "color": "green", "fontWeight": "bold"},
                            ],
                        ),
                    ],
                    style={"marginBottom": "40px"},
                ),
            ),
        ],
        style={"fontFamily": "system-ui, sans-serif", "backgroundColor": "#fff", "minHeight": "100vh"},
    )

    # ============================
    # Callback principal
    # ============================
    @app.callback(
        Output("pipe-kpis", "children"),
        Output("pipe-duration-graph", "figure"),
        Output("pipe-table", "data"),
        Output("pipe-table", "columns"),
        Output("pipe-last-update", "children"),
        Input("pipe-interval", "n_intervals"),
        Input("pipe-refresh", "n_clicks"),
        prevent_initial_call=False,
    )
    def update_pipeline_dashboard(_tick, _clicks):
        # 1) Appels API
        stats = _safe_get(f"{PIPELINE_API}/stats")
        runs = _safe_get(f"{PIPELINE_API}/")

        # Gestion erreurs API
        if "__error__" in runs:
            err = runs["__error__"]
            kpis_children = [html.Div(f"Erreur runs: {err}", style={"color": "red"})]
            fig = px.scatter(title="Erreur chargement données")
            return kpis_children, fig, [], [], "⚠️ Erreur API"

        if "__error__" in stats:
            # Fallback minimal si /stats indispo
            stats = {"total_runs": 0, "success_rate": 0.0, "avg_duration_sec": 0.0, "last_failure": None}

        # 2) KPIs
        total_runs = int(stats.get("total_runs") or 0)
        success_rate = float(stats.get("success_rate") or 0.0)
        avg_duration = float(stats.get("avg_duration_sec") or 0.0)
        last_failure = stats.get("last_failure") or "Aucun"

        kpis_children = html.Div(
            [
                _kpi_card("Total runs", f"{total_runs}", "#2563eb"),
                _kpi_card("Taux de succès", f"{success_rate:.2f}%", "#059669"),
                _kpi_card("Durée moyenne (s)", f"{avg_duration:.1f}", "#9333ea"),
            ],
            className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl mx-auto my-6",
        )

        # 3) DataFrame runs
        df = pd.DataFrame(runs.get("runs", []))
        if df.empty:
            fig = px.scatter(title="Aucune exécution disponible")
            return kpis_children, fig, [], [], "—"

        # Colonnes attendues (sécurise l'affichage)
        expected = ["id", "run_type", "status", "triggered_by", "start_time", "end_time", "duration_sec"]
        for c in expected:
            if c not in df.columns:
                df[c] = None

        # Typage & tri
        if "start_time" in df.columns:
            df["start_time"] = pd.to_datetime(df["start_time"], errors="coerce")
        if "end_time" in df.columns:
            df["end_time"] = pd.to_datetime(df["end_time"], errors="coerce")
        df = df.sort_values("start_time")

        # 4) Graphique durée vs temps
        fig = px.line(
            df,
            x="start_time",
            y="duration_sec",
            color="status",
            markers=True,
            title="Durée des exécutions du pipeline (secondes)",
            labels={"start_time": "Début", "duration_sec": "Durée (s)"},
        )
        fig.update_layout(template="plotly_white", title_x=0.5, height=520, margin=dict(l=40, r=40, t=80, b=40))

        # 5) Tableau runs (ordre inverse : plus récent en haut)
        table_df = df.sort_values("start_time", ascending=False).copy()
        display_cols = ["id", "run_type", "status", "triggered_by", "start_time", "end_time", "duration_sec"]
        table_df = table_df[display_cols]
        # Formatage lisible
        for col in ["start_time", "end_time"]:
            table_df[col] = table_df[col].dt.strftime("%Y-%m-%d %H:%M:%S").fillna("—")
        table_df["duration_sec"] = table_df["duration_sec"].map(lambda x: f"{x:.0f}" if pd.notnull(x) else "—")

        columns = [{"name": c.replace("_", " ").title(), "id": c} for c in display_cols]

        return kpis_children, fig, table_df.to_dict("records"), columns, "Dernière mise à jour : maintenant"
