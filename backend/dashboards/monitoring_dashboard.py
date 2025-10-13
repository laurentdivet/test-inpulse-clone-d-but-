#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧠 Dashboard : Monitoring & Alertes – Inpulse-AI Clone (Phase 9.15 stable)
------------------------------------------------------------
Version alignée sur le modèle stable (overview / sales) :
 - Lecture du rapport pipeline_status_report.json
 - Lecture ORM des alertes (AlertLog)
 - Rafraîchissement manuel uniquement
 - Layout unique + placeholders initiaux
============================================================
"""

import os
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple

import pandas as pd
import plotly.graph_objs as go
from dash import html, dcc, dash_table
from dash.dependencies import Input, Output

from backend.db import SessionLocal
from backend.models.alert_log import AlertLog

# ============================================================
# 🔧 Config & chemins
# ============================================================
BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
STATUS_PATH = os.path.join(EXPORT_DIR, "pipeline_status_report.json")


# ============================================================
# 🧩 Helpers
# ============================================================
def _load_status_json() -> Dict[str, Any]:
    if os.path.exists(STATUS_PATH):
        try:
            with open(STATUS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "generated_at": None,
        "db_status": {"status": "unknown"},
        "cron": {"overall": "unknown"},
        "routes": {"status": "unknown"},
        "summary": {"health": "unknown"},
    }


def _fetch_alerts(
    start_dt: Optional[datetime],
    end_dt: Optional[datetime],
    level: Optional[str],
    source: Optional[str],
    limit: int = 500,
) -> pd.DataFrame:
    """Récupère les alertes depuis la base SQL avec filtres."""
    with SessionLocal() as db:
        q = db.query(AlertLog)
        if start_dt:
            q = q.filter(AlertLog.created_at >= start_dt)
        if end_dt:
            q = q.filter(AlertLog.created_at < end_dt)
        if level and level.lower() != "all":
            q = q.filter(AlertLog.level == level.upper())
        if source and source.lower() != "all":
            q = q.filter(AlertLog.source == source)
        q = q.order_by(AlertLog.created_at.desc()).limit(limit)
        rows = q.all()

    if not rows:
        return pd.DataFrame()

    data = [
        {
            "id": r.id,
            "created_at": r.created_at,
            "level": r.level,
            "source": r.source,
            "message": r.message,
            "sent_to": r.sent_to,
            "status": r.status,
        }
        for r in rows
    ]
    df = pd.DataFrame(data)
    df["created_at_str"] = pd.to_datetime(df["created_at"]).dt.strftime("%Y-%m-%d %H:%M:%S")
    return df


def _timeline_figure(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return go.Figure(layout={"title": "Aucune donnée disponible pour la timeline"})
    g = (
        df.assign(bucket=df["created_at"].dt.floor("H"))
        .groupby(["bucket", "level"], as_index=False)
        .size()
        .rename(columns={"size": "count"})
    )
    fig = go.Figure()
    for lvl in sorted(g["level"].unique()):
        sub = g[g["level"] == lvl]
        fig.add_trace(go.Scatter(x=sub["bucket"], y=sub["count"], mode="lines+markers", name=lvl))
    fig.update_layout(
        title="⏱️ Timeline des alertes (par heure)",
        xaxis_title="Heure",
        yaxis_title="Nombre d’alertes",
        hovermode="x unified",
        template="plotly_white",
        margin=dict(l=40, r=20, t=60, b=40),
    )
    return fig


def _levels_bar_figure(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return go.Figure(layout={"title": "Aucune donnée disponible"})
    g = df.groupby("level", as_index=False).size().rename(columns={"size": "count"})
    fig = go.Figure(go.Bar(x=g["level"], y=g["count"], text=g["count"], textposition="outside"))
    fig.update_layout(
        title="📊 Volume d’alertes par niveau",
        xaxis_title="Niveau",
        yaxis_title="Nombre d’alertes",
        template="plotly_white",
        margin=dict(l=40, r=20, t=60, b=40),
    )
    return fig


def _health_badge(value: str) -> html.Span:
    color = {
        "ok": "#2ECC71",
        "healthy": "#2ECC71",
        "warning": "#F1C40F",
        "error": "#E74C3C",
        "failed": "#E74C3C",
        "unknown": "#95A5A6",
    }.get(str(value).lower(), "#95A5A6")
    return html.Span(
        str(value).upper(),
        style={
            "background": color,
            "color": "white",
            "padding": "4px 8px",
            "borderRadius": "6px",
            "fontWeight": "600",
            "fontSize": "12px",
        },
    )


# ============================================================
# 🧱 Layout principal
# ============================================================
def layout_content():
    """Structure principale du dashboard Monitoring."""
    now = datetime.now()
    default_start = now - timedelta(days=7)
    status = _load_status_json()

    return [
        html.H2("🧠 Supervision & Alertes", style={"textAlign": "center", "fontWeight": "bold", "marginTop": "20px"}),

        html.Div(
            [
                html.Button(
                    "🔁 Actualiser les données",
                    id="mon-refresh",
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
                html.Span(id="mon-last-update", style={"marginLeft": "12px", "color": "#555"}),
            ],
            style={"textAlign": "center", "margin": "12px 0"},
        ),

        html.Div(
            [
                html.Div(
                    [_health_badge(status.get("summary", {}).get("health", "unknown")), html.Div("Santé globale")],
                    className="shadow rounded-lg p-4 bg-white text-center",
                ),
                html.Div(
                    [_health_badge(status.get("db_status", {}).get("status", "unknown")), html.Div("Base de données")],
                    className="shadow rounded-lg p-4 bg-white text-center",
                ),
                html.Div(
                    [_health_badge(status.get("cron", {}).get("overall", "unknown")), html.Div("Crons")],
                    className="shadow rounded-lg p-4 bg-white text-center",
                ),
                html.Div(
                    [_health_badge(status.get("routes", {}).get("status", "unknown")), html.Div("Routes API")],
                    className="shadow rounded-lg p-4 bg-white text-center",
                ),
            ],
            style={"display": "grid", "gridTemplateColumns": "repeat(auto-fit,minmax(220px,1fr))", "gap": "12px", "margin": "20px auto"},
        ),

        html.Div(
            [
                html.H4("Période :", style={"marginRight": "8px"}),
                dcc.DatePickerRange(
                    id="mon-f-date",
                    start_date=default_start.date(),
                    end_date=now.date(),
                    display_format="YYYY-MM-DD",
                ),
                dcc.Dropdown(
                    id="mon-f-level",
                    options=[{"label": l, "value": l} for l in ["all", "INFO", "WARNING", "ERROR", "CRITICAL"]],
                    value="all",
                    clearable=False,
                    style={"width": "180px"},
                ),
                dcc.Dropdown(
                    id="mon-f-source",
                    options=[{"label": s, "value": s} for s in ["all", "pipeline", "cron", "routes", "system", "weather"]],
                    value="all",
                    clearable=False,
                    style={"width": "180px"},
                ),
            ],
            style={"display": "flex", "gap": "12px", "flexWrap": "wrap", "justifyContent": "center", "marginBottom": "20px"},
        ),

        html.Div(
            [
                html.Div(dcc.Graph(id="mon-fig-timeline"), className="shadow rounded-lg p-4 bg-white"),
                html.Div(dcc.Graph(id="mon-fig-levels"), className="shadow rounded-lg p-4 bg-white"),
            ],
            style={"display": "grid", "gridTemplateColumns": "repeat(auto-fit,minmax(420px,1fr))", "gap": "20px", "marginBottom": "20px"},
        ),

        html.Div(
            [
                html.H4("🚨 Alertes récentes", style={"textAlign": "center", "marginBottom": "12px"}),
                dash_table.DataTable(
                    id="mon-table",
                    page_size=15,
                    style_cell={"textAlign": "left", "padding": "6px"},
                    style_header={"fontWeight": "700", "backgroundColor": "#2563eb", "color": "white"},
                    style_table={"overflowX": "auto"},
                    filter_action="native",
                    sort_action="native",
                    data=[],
                    columns=[
                        {"name": "Date", "id": "created_at_str"},
                        {"name": "Niveau", "id": "level"},
                        {"name": "Source", "id": "source"},
                        {"name": "Message", "id": "message"},
                        {"name": "Destinataires", "id": "sent_to"},
                        {"name": "Statut", "id": "status"},
                    ],
                ),
            ],
            style={"background": "#fff", "padding": "20px", "borderRadius": "10px", "boxShadow": "0 2px 10px rgba(0,0,0,0.08)"},
        ),
    ]


# ============================================================
# 🔄 Callbacks
# ============================================================
def register_callbacks(app):
    @app.callback(
        Output("mon-fig-timeline", "figure"),
        Output("mon-fig-levels", "figure"),
        Output("mon-table", "data"),
        Output("mon-last-update", "children"),
        Input("mon-refresh", "n_clicks"),
        Input("mon-f-date", "start_date"),
        Input("mon-f-date", "end_date"),
        Input("mon-f-level", "value"),
        Input("mon-f-source", "value"),
        prevent_initial_call=True,
    )
    def _update_dashboard(_n, start_date, end_date, level, source) -> Tuple[Any, Any, Any, str]:
        start_dt = datetime.fromisoformat(start_date) if start_date else None
        end_dt = (datetime.fromisoformat(end_date) + timedelta(days=1)) if end_date else None

        df = _fetch_alerts(start_dt, end_dt, level, source, limit=1000)
        fig_timeline = _timeline_figure(df)
        fig_levels = _levels_bar_figure(df)
        data = df.sort_values("created_at", ascending=False).to_dict(orient="records") if not df.empty else []

        return (
            fig_timeline,
            fig_levels,
            data,
            f"Dernière mise à jour : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ✅",
        )


# ============================================================
# 🔗 Intégration FastAPI
# ============================================================
def register_layout(app):
    """Appelée par main.py pour initialiser le dashboard monitoring."""
    app.layout = html.Div(layout_content())
    register_callbacks(app)


# Compat descendante
def layout(app):
    register_layout(app)
