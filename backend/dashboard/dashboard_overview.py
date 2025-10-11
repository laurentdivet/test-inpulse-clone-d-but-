#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================
🧭 Dashboard Overview — Inpulse-AI Clone (Délice’Go)
-------------------------------------------------------------
Vue unique “executive” qui agrège :
  • KPI pipeline & ventes
  • Ventes prévues vs réelles (line)
  • Erreurs MAE / RMSE / MAPE (line)
  • Précision (MAPE) par produit (heatmap)
  • Timeline des runs
  • Top produits / top fournisseurs (si vues dispo)
Usage :
    PYTHONPATH=. python3 backend/dashboard/dashboard_overview.py
=============================================================
"""

import os
import pandas as pd
import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from dotenv import load_dotenv

# ============================================================
# ⚙️ Connexion DB
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
ENV_PATH = os.path.join(BACKEND_DIR, ".env")
if not os.path.exists(ENV_PATH):
    ENV_PATH = os.path.abspath(os.path.join(BACKEND_DIR, "..", ".env"))

load_dotenv(ENV_PATH)

DB_USER = os.getenv("DB_USER", "inpulse")
DB_PASS = quote_plus(os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!"))
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

ENGINE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(ENGINE_URL)

# ============================================================
# 🔌 Utils
# ============================================================
def load_view(view_name: str) -> pd.DataFrame:
    try:
        df = pd.read_sql(f"SELECT * FROM {view_name}", engine)
        df.columns = [c.lower() for c in df.columns]
        return df
    except Exception as e:
        print(f"⚠️ Erreur de chargement {view_name}: {e}")
        return pd.DataFrame()

def kpi_card(title: str, value: str, subtitle: str = "") -> html.Div:
    return html.Div([
        html.Div(title, style={"fontSize": "14px", "opacity": 0.7}),
        html.Div(value, style={"fontSize": "28px", "fontWeight": "700", "margin": "6px 0"}),
        html.Div(subtitle, style={"fontSize": "12px", "opacity": 0.6})
    ], style={
        "background": "white",
        "padding": "16px 18px",
        "borderRadius": "14px",
        "boxShadow": "0 2px 10px rgba(0,0,0,0.06)"
    })

def empty_block(msg: str) -> html.Div:
    return html.Div(msg, style={
        "padding": "18px",
        "border": "1px dashed #cbd5e1",
        "borderRadius": "10px",
        "background": "#f8fafc",
        "color": "#334155"
    })

# ============================================================
# 📊 Sections (graphiques)
# ============================================================
def section_sales_vs_forecast():
    df = load_view("dashboard_sales_overview_src")
    if df.empty or "date" not in df.columns:
        return empty_block("Aucune donnée dans dashboard_sales_overview_src.")
    df["date"] = pd.to_datetime(df["date"])
    ycols = [c for c in df.columns if "sales" in c]
    if not ycols:
        return empty_block("Pas de colonnes de ventes à tracer.")
    fig = px.line(df.sort_values("date"), x="date", y=ycols,
                  title="📊 Ventes réelles vs prévues", markers=True)
    fig.update_layout(template="plotly_white", legend_title="")
    return dcc.Graph(figure=fig)

def section_error_metrics():
    df = load_view("dashboard_sales_overview_src")
    if df.empty or "date" not in df.columns:
        return empty_block("Aucune donnée de métriques globale.")
    df["date"] = pd.to_datetime(df["date"])
    y = [c for c in ["mae", "rmse", "mape"] if c in df.columns]
    if not y:
        return empty_block("Colonnes MAE/RMSE/MAPE manquantes.")
    fig = px.line(df.sort_values("date"), x="date", y=y,
                  title="📉 Évolution des erreurs (MAE / RMSE / MAPE)", markers=True)
    fig.update_layout(template="plotly_white", legend_title="")
    return dcc.Graph(figure=fig)

def section_accuracy_heatmap():
    df = load_view("dashboard_forecast_accuracy_overview")
    req = {"forecast_date", "menu_item_id", "mape"}
    if df.empty or not req.issubset(df.columns):
        return empty_block("Données insuffisantes pour la heatmap de précision.")
    df["forecast_date"] = pd.to_datetime(df["forecast_date"])
    for c in ["mae", "rmse", "mape"]:
        if c in df.columns: df[c] = pd.to_numeric(df[c], errors="coerce")
    fig = px.density_heatmap(df, x="forecast_date", y="menu_item_id", z="mape",
                             title="🎯 Heatmap précision modèle (MAPE)",
                             color_continuous_scale="RdYlGn_r")
    fig.update_layout(template="plotly_white")
    return dcc.Graph(figure=fig)

def section_pipeline_timeline():
    df = load_view("dashboard_pipeline_runs_src")  # vue détaillée
    req = {"started_at", "ended_at", "run_type", "status"}
    if df.empty or not req.issubset(df.columns):
        return empty_block("Données insuffisantes pour la timeline Pipeline.")
    df["started_at"] = pd.to_datetime(df["started_at"], errors="coerce")
    df["ended_at"] = pd.to_datetime(df["ended_at"], errors="coerce")
    fig = px.timeline(df, x_start="started_at", x_end="ended_at",
                      y="run_type", color="status",
                      title="⚙️ Timeline des exécutions du pipeline")
    fig.update_layout(template="plotly_white", xaxis_title="Date", yaxis_title="Type")
    return dcc.Graph(figure=fig)

def section_top_products():
    # Optionnel : affichée si la vue existe
    df = load_view("dashboard_products_top5")
    if df.empty:
        return empty_block("Vue dashboard_products_top5 indisponible.")
    # Colonnes possibles : menu_item_id | product_name | total_predicted | total_actual
    y = "total_predicted" if "total_predicted" in df.columns else None
    if not y:
        return empty_block("Colonnes top produits manquantes.")
    x = "product_name" if "product_name" in df.columns else "menu_item_id"
    fig = px.bar(df.sort_values(y, ascending=True),
                 x=y, y=x, orientation="h", title="🏆 Top 5 Produits (prévus)")
    fig.update_layout(template="plotly_white", yaxis=dict(categoryorder="total ascending"))
    return dcc.Graph(figure=fig)

def section_top_suppliers():
    df = load_view("dashboard_suppliers_top5")
    if df.empty:
        return empty_block("Vue dashboard_suppliers_top5 indisponible.")
    y = None
    for cand in ["total_spent", "total_purchases", "total_orders"]:
        if cand in df.columns:
            y = cand; break
    if not y:
        return empty_block("Colonnes top fournisseurs manquantes.")
    x = "supplier_name" if "supplier_name" in df.columns else "supplier_id"
    fig = px.bar(df.sort_values(y, ascending=True),
                 x=y, y=x, orientation="h", title="🤝 Top 5 Fournisseurs")
    fig.update_layout(template="plotly_white", yaxis=dict(categoryorder="total ascending"))
    return dcc.Graph(figure=fig)

# ============================================================
# 🧮 KPI (pipeline + ventes)
# ============================================================
def kpi_row():
    # Pipeline KPIs depuis la vue agrégée si dispo
    agg = load_view("dashboard_pipeline_runs")
    src = load_view("dashboard_pipeline_runs_src")
    sales = load_view("dashboard_sales_overview_src")

    # KPI Pipeline
    if not agg.empty:
        success_rate = f"{round(agg.get('success_rate', pd.Series([0])).mean(), 1)} %"
        total_runs = int(agg.get('total_runs', pd.Series([0])).sum())
        avg_duration = f"{round(agg.get('avg_duration_sec', pd.Series([0])).mean(), 1)} s"
        last_msg = (agg.get('last_message', pd.Series(["Aucun"])).dropna().astype(str).iloc[0]
                    if 'last_message' in agg.columns and not agg['last_message'].dropna().empty else "Aucun")
    else:
        # fallback sur la vue src
        if not src.empty:
            total_runs = len(src)
            succ = (src["status"].str.lower() == "success").sum() if "status" in src.columns else 0
            success_rate = f"{round(100 * succ / max(total_runs, 1), 1)} %"
            avg_duration = f"{round(pd.to_numeric(src.get('duration_seconds', pd.Series([0])), errors='coerce').mean(), 1)} s"
            last_msg = "—"
        else:
            success_rate, total_runs, avg_duration, last_msg = "0 %", 0, "0 s", "—"

    # KPI Ventes (globales dernières 7j)
    if not sales.empty and "date" in sales.columns:
        sales["date"] = pd.to_datetime(sales["date"])
        recent = sales.sort_values("date").tail(7)
        pred_col = next((c for c in recent.columns if "total_predicted" in c), None)
        act_col = next((c for c in recent.columns if "total_actual" in c), None)
        total_pred = float(recent[pred_col].sum()) if pred_col else 0.0
        total_act = float(recent[act_col].sum()) if act_col else 0.0
        sales_subtitle = "Somme 7 derniers jours"
    else:
        total_pred, total_act, sales_subtitle = 0.0, 0.0, "Données indisponibles"

    grid = {
        "display": "grid",
        "gridTemplateColumns": "repeat(4, 1fr)",
        "gap": "14px",
        "marginBottom": "18px"
    }
    return html.Div([
        kpi_card("✅ Taux de succès pipeline", success_rate),
        kpi_card("⚙️ Total runs", str(total_runs)),
        kpi_card("⏱️ Durée moyenne runs", avg_duration),
        kpi_card("💶 Ventes prév. / réelles (7j)",
                 f"{int(total_pred)} / {int(total_act)}", sales_subtitle)
    ], style=grid)

# ============================================================
# 🎨 Layout Overview (2 colonnes responsive)
# ============================================================
app = dash.Dash(__name__, suppress_callback_exceptions=True)
app.title = "Délice’Go — Overview"

page_style = {
    "padding": "24px 28px",
    "background": "#f1f5f9",
    "minHeight": "100vh",
    "fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Inter, Helvetica, Arial"
}
grid_2cols = {
    "display": "grid",
    "gridTemplateColumns": "1.4fr 1fr",
    "gap": "18px",
}
grid_2cols_bottom = {
    "display": "grid",
    "gridTemplateColumns": "1fr 1fr",
    "gap": "18px",
    "marginTop": "18px"
}
panel_style = {
    "background": "white",
    "padding": "16px",
    "borderRadius": "14px",
    "boxShadow": "0 2px 10px rgba(0,0,0,0.06)"
}

app.layout = html.Div([
    html.H1("🧭 Overview — Inpulse-AI Clone (Délice’Go)",
            style={"marginBottom": "10px"}),
    html.Div("Vue exécutive tout-en-un : KPIs, ventes, précision, pipeline.",
             style={"opacity": 0.7, "marginBottom": "18px"}),

    # KPI Row
    kpi_row(),

    # Ligne haute : Ventes vs Prévues | Erreurs
    html.Div([
        html.Div([
            html.H3("Ventes prévues vs réelles", style={"marginBottom": "8px"}),
            section_sales_vs_forecast()
        ], style=panel_style),
        html.Div([
            html.H3("Erreurs de prévision", style={"marginBottom": "8px"}),
            section_error_metrics()
        ], style=panel_style),
    ], style=grid_2cols),

    # Ligne basse : Heatmap précision | Timeline Pipeline
    html.Div([
        html.Div([
            html.H3("Précision (MAPE) par produit", style={"marginBottom": "8px"}),
            section_accuracy_heatmap()
        ], style=panel_style),
        html.Div([
            html.H3("Historique du pipeline", style={"marginBottom": "8px"}),
            section_pipeline_timeline()
        ], style=panel_style),
    ], style=grid_2cols_bottom),

    # Ligne optionnelle : Top Produits | Top Fournisseurs (si vues dispo)
    html.Div([
        html.Div([
            html.H3("Top produits", style={"marginBottom": "8px"}),
            section_top_products()
        ], style=panel_style),
        html.Div([
            html.H3("Top fournisseurs", style={"marginBottom": "8px"}),
            section_top_suppliers()
        ], style=panel_style),
    ], style=grid_2cols_bottom)
], style=page_style)

# ============================================================
# ▶️ Run
# ============================================================
if __name__ == "__main__":
    print("✅ Overview lancé sur http://127.0.0.1:8070")
    app.run_server(debug=True, port=8070)
