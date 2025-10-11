#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================
🏠 Dashboard Global — Délice’Go / Inpulse-AI Clone
-------------------------------------------------------------
• 🧭 Sidebar
• 🏠 Overview exécutif (KPI)
• 🏭 Onglet "Production & Opérations" (redirection module)
• 📈 Forecast, 💡 Metrics, 🎯 Accuracy, 💶 Sales, ⚙️ Pipeline
=============================================================
"""

import os
from datetime import datetime

import pandas as pd
import dash
from dash import dcc, html, no_update
from dash.dependencies import Input, Output
import plotly.express as px
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from dotenv import load_dotenv
import dash_bootstrap_components as dbc

# ============================================================
# ⚙️ Connexion MySQL & environnement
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

EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

# ============================================================
# 📥 Utilitaires
# ============================================================
def load_view(view_name: str) -> pd.DataFrame:
    """Charge une vue SQL en DataFrame (noms de colonnes en lowercase)."""
    try:
        df = pd.read_sql(f"SELECT * FROM {view_name}", engine)
        df.columns = [c.lower() for c in df.columns]
        return df
    except Exception as e:
        print(f"⚠️ Erreur chargement {view_name}: {e}")
        return pd.DataFrame()

def kpi_card(title, value, color="#10b981"):
    """Carte KPI stylisée."""
    return html.Div([
        html.H4(title, style={"color": "#334155", "marginBottom": "6px"}),
        html.H2(value, style={"color": color, "fontWeight": "700", "margin": "0"})
    ], style={
        "flex": "1",
        "margin": "10px",
        "padding": "20px",
        "borderRadius": "12px",
        "backgroundColor": "white",
        "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
        "textAlign": "center",
        "minWidth": "180px"
    })

# ============================================================
# 🏠 Vue d’ensemble exécutive
# ============================================================
def view_overview():
    df_forecast = load_view("dashboard_forecast")
    df_metrics = load_view("dashboard_forecast_metrics")
    df_pipeline = load_view("dashboard_pipeline_runs")

    # Sécurisation numérique
    mape_series = pd.to_numeric(df_metrics.get("mape", pd.Series(dtype=float)), errors="coerce") if not df_metrics.empty else pd.Series(dtype=float)
    success_series = pd.to_numeric(df_pipeline.get("success_rate", pd.Series(dtype=float)), errors="coerce") if not df_pipeline.empty else pd.Series(dtype=float)

    total_forecasts = len(df_forecast) if not df_forecast.empty else 0
    avg_mape = round(mape_series.dropna().mean() or 0, 2)
    success_rate = round(success_series.dropna().mean() or 0, 1)
    total_runs = len(df_pipeline) if not df_pipeline.empty else 0

    kpi_row = html.Div([
        kpi_card("📈 Total prévisions", f"{total_forecasts:,}"),
        kpi_card("🎯 MAPE moyen", f"{avg_mape}%"),
        kpi_card("⚙️ Taux de succès pipeline", f"{success_rate}%"),
        kpi_card("🧠 Total runs", total_runs),
    ], style={"display": "flex", "flexWrap": "wrap", "justifyContent": "space-between", "marginBottom": "20px"})

    # Graph de prévisions (essaie plusieurs colonnes)
    graph = html.Div("⚠️ Pas de données disponibles.", style={"color": "red"})
    if not df_forecast.empty:
        df_recent = df_forecast.tail(30).copy()
        if "total_predicted_qty" in df_recent.columns:
            ycol = "total_predicted_qty"
        elif "predicted_qty_detail" in df_recent.columns:
            ycol = "predicted_qty_detail"
        elif "predicted_sales_total" in df_recent.columns:
            ycol = "predicted_sales_total"
        else:
            ycol = None

        if ycol:
            fig = px.line(df_recent, x="forecast_date", y=ycol,
                          color="menu_item_id", title="📊 Prévisions récentes", markers=True)
            fig.update_layout(template="plotly_white")
            graph = dcc.Graph(figure=fig)

    return html.Div([
        html.H2("🏠 Vue d’ensemble — Délice’Go", style={"textAlign": "center", "marginTop": "6px"}),
        kpi_row,
        graph
    ])

# ============================================================
# 🏭 Vue Production & Opérations (redirection)
# ============================================================
def view_operations_redirect():
    """Affiche une page de redirection vers le dashboard opérations."""
    return html.Div([
        html.H2("🏭 Module Production & Opérations", style={"textAlign": "center", "marginBottom": "30px"}),
        html.P("Ce module affiche les stocks, fournisseurs, recettes et ingrédients.",
               style={"textAlign": "center"}),
        html.Button("🧭 Ouvrir le module sur le port 8051", id="btn-open-ops",
                    n_clicks=0,
                    style={
                        "padding": "12px 20px",
                        "borderRadius": "10px",
                        "border": "none",
                        "background": "#9333ea",
                        "color": "white",
                        "fontSize": "16px",
                        "cursor": "pointer",
                        "display": "block",
                        "margin": "30px auto"
                    }),
        html.Div(id="ops-status", style={"textAlign": "center", "marginTop": "15px", "color": "#2563eb"})
    ])

# ============================================================
# 🍣 Vue Recettes & Coûts
# ============================================================
def view_recipes_costs():
    df = load_view("dashboard_recipes_costs_overview")
    if df.empty:
        return html.Div("⚠️ Aucune donnée de recette disponible.", style={"color": "red"})

    # Conversion numérique sûre
    for c in ["total_cost", "avg_ingredient_cost", "cost_share_pct", "ingredient_count"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

    # === KPI globaux ===
    total_recipes = len(df)
    total_cost = round(df.get("total_cost", pd.Series(dtype=float)).sum(), 2)
    avg_cost = round(df.get("avg_ingredient_cost", pd.Series(dtype=float)).mean() or 0, 2)
    avg_ingredients = round(df.get("ingredient_count", pd.Series(dtype=float)).mean() or 0, 1)

    kpi_row = html.Div([
        kpi_card("🍱 Recettes totales", total_recipes),
        kpi_card("💰 Coût total cumulé", f"{total_cost:.2f} €"),
        kpi_card("⚖️ Coût moyen ingrédient", f"{avg_cost:.2f} €"),
        kpi_card("🥣 Ingrédients moyens/recette", avg_ingredients)
    ], style={"display": "flex", "flexWrap": "wrap", "justifyContent": "space-between", "marginBottom": "20px"})

    # === Graphique circulaire (part du coût total par recette) ===
    if "recipe_name" in df.columns and "total_cost" in df.columns:
        fig_pie = px.pie(
            df,
            names="recipe_name",
            values="total_cost",
            title="🥧 Répartition du coût total par recette",
            hole=0.45,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_pie.update_layout(template="plotly_white")
        pie_graph = dcc.Graph(figure=fig_pie)
    else:
        pie_graph = html.Div("⚠️ Colonnes manquantes pour le camembert.", style={"color": "red"})

    # === Barres horizontales (Top 5 recettes les plus coûteuses) ===
    if "total_cost" in df.columns and "recipe_name" in df.columns:
        top5 = df.nlargest(5, "total_cost")
        fig_bar = px.bar(
            top5,
            x="total_cost",
            y="recipe_name",
            orientation="h",
            title="🥇 Top 5 recettes par coût total",
            text="total_cost",
            color="total_cost",
            color_continuous_scale="Viridis"
        )
        fig_bar.update_traces(texttemplate="%{text:.2f} €", textposition="outside")
        fig_bar.update_layout(template="plotly_white", yaxis={"categoryorder": "total ascending"})
        bar_graph = dcc.Graph(figure=fig_bar)
    else:
        bar_graph = html.Div("⚠️ Colonnes manquantes pour le classement top5.", style={"color": "red"})

    return html.Div([
        html.H2("🍣 Recettes & Coûts", style={"textAlign": "center", "marginTop": "6px"}),
        kpi_row,
        html.Div([
            html.Div(pie_graph, style={"flex": "1", "minWidth": "400px"}),
            html.Div(bar_graph, style={"flex": "1", "minWidth": "400px"}),
        ], style={"display": "flex", "flexWrap": "wrap", "gap": "20px", "marginTop": "20px"})
    ])

# ============================================================
# 📈 Vues analytiques (autonomes)
# ============================================================
def graph_forecast():
    df = load_view("dashboard_forecast")
    if df.empty:
        return html.Div("⚠️ Aucune donnée de prévision disponible.", style={"color": "red"})
    df = df.copy()
    if "total_predicted_qty" in df.columns:
        ycol = "total_predicted_qty"
    elif "predicted_qty_detail" in df.columns:
        ycol = "predicted_qty_detail"
    elif "predicted_sales_total" in df.columns:
        ycol = "predicted_sales_total"
    else:
        return html.Div("⚠️ Colonne de prévisions introuvable.", style={"color": "red"})
    fig = px.line(df, x="forecast_date", y=ycol, color="menu_item_id",
                  title="📈 Prévisions de ventes", markers=True)
    fig.update_layout(template="plotly_white")
    return dcc.Graph(figure=fig)

def graph_metrics():
    df = load_view("dashboard_forecast_metrics")
    if df.empty:
        return html.Div("⚠️ Pas de métriques disponibles.", style={"color": "red"})
    for c in ["mae", "rmse", "mape"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    ycols = [c for c in ["mae", "rmse", "mape"] if c in df.columns]
    if not ycols:
        return html.Div("⚠️ Aucune colonne de métrique attendue (mae/rmse/mape).", style={"color": "red"})
    fig = px.line(df, x="forecast_date", y=ycols,
                  title="📉 Évolution des erreurs (MAE / RMSE / MAPE)", markers=True)
    fig.update_layout(template="plotly_white")
    return dcc.Graph(figure=fig)

def graph_accuracy():
    df = load_view("dashboard_forecast_accuracy_overview")
    if df.empty:
        return html.Div("⚠️ Pas de données de précision.", style={"color": "red"})
    if "mape" in df.columns:
        df["mape"] = pd.to_numeric(df["mape"], errors="coerce")
    fig = px.density_heatmap(df, x="forecast_date", y="menu_item_id", z="mape",
                             title="🎯 Heatmap de précision du modèle (MAPE)",
                             color_continuous_scale="RdYlGn_r")
    fig.update_layout(template="plotly_white")
    return dcc.Graph(figure=fig)

def graph_sales():
    df = load_view("dashboard_sales_overview_src")
    if df.empty:
        return html.Div("⚠️ Pas de données de ventes.", style={"color": "red"})
    ycols = [c for c in df.columns if "sales" in c and c != "sales"]  # garde colonnes *_sales
    if not ycols:
        ycols = [c for c in df.columns if "sales" in c]
    fig = px.line(df, x="date", y=ycols, title="💶 Ventes prévues vs réelles", markers=True)
    fig.update_layout(template="plotly_white")
    return dcc.Graph(figure=fig)

def graph_pipeline():
    df = load_view("dashboard_pipeline_runs_src")
    if df.empty:
        return html.Div("⚙️ Aucune exécution pipeline enregistrée.", style={"color": "#64748b"})
    df = df.copy()
    if "started_at" in df.columns: df["started_at"] = pd.to_datetime(df["started_at"], errors="coerce")
    if "ended_at" in df.columns: df["ended_at"] = pd.to_datetime(df["ended_at"], errors="coerce")
    if not {"started_at", "ended_at", "id"}.issubset(df.columns):
        return html.Div("⚠️ Colonnes manquantes pour l'historique du pipeline.", style={"color": "red"})
    fig = px.timeline(df, x_start="started_at", x_end="ended_at", y="id",
                      color="status" if "status" in df.columns else None,
                      title="🧱 Historique du pipeline")
    fig.update_layout(template="plotly_white", xaxis_title="Date", yaxis_title="Run ID")
    return dcc.Graph(figure=fig)

def kpi_pipeline():
    df = load_view("dashboard_pipeline_runs")
    if df.empty:
        return html.Div("⚙️ Aucun run enregistré pour l’instant.", style={"color": "#64748b"})
    total_rows = len(df)
    success_count = int(pd.to_numeric(df.get("success_count", pd.Series(dtype=float)), errors="coerce").fillna(0).sum())
    fail_count = int(pd.to_numeric(df.get("fail_count", pd.Series(dtype=float)), errors="coerce").fillna(0).sum())
    success_rate = round(pd.to_numeric(df.get("success_rate", pd.Series(dtype=float)), errors="coerce").dropna().mean() or 0, 1)
    avg_duration = round(pd.to_numeric(df.get("avg_duration_sec", pd.Series(dtype=float)), errors="coerce").dropna().mean() or 0, 1)
    last_message = df.get("last_message", pd.Series(["Aucun message."])).dropna().astype(str)
    last_message = last_message.iloc[0] if not last_message.empty else "Aucun message."

    card_style = {
        "display": "inline-block",
        "margin": "10px",
        "padding": "18px",
        "borderRadius": "12px",
        "backgroundColor": "white",
        "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
        "width": "22%",
        "minWidth": "220px",
        "textAlign": "center"
    }

    return html.Div([
        html.H3("📊 Indicateurs Pipeline", style={"textAlign": "center"}),
        html.Div([
            html.Div([html.H4("✅ Taux de succès"), html.H2(f"{success_rate} %")], style=card_style),
            html.Div([html.H4("⚙️ Total runs"), html.H2(total_rows)], style=card_style),
            html.Div([html.H4("⏱️ Durée moyenne"), html.H2(f"{avg_duration} s")], style=card_style),
            html.Div([html.H4("💬 Dernier message"), html.P(last_message[:120] + ("..." if len(last_message) > 120 else ""))], style=card_style),
        ], style={"textAlign": "center"})
    ])

# ============================================================
# 🎨 Layout Dash
# ============================================================
app = dash.Dash(__name__, suppress_callback_exceptions=True, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Délice’Go — Dashboard Global"

sidebar_style = {
    "position": "fixed",
    "left": "0",
    "top": "0",
    "bottom": "0",
    "width": "230px",
    "backgroundColor": "#1e293b",
    "padding": "30px 10px",
    "color": "white",
}

content_style = {
    "marginLeft": "250px",
    "padding": "20px 36px",
    "backgroundColor": "#f8fafc",
    "minHeight": "100vh",
}

app.layout = html.Div([
    html.Div([
        html.H2("Délice’Go", style={"textAlign": "center", "fontWeight": "700"}),
        html.Hr(style={"borderColor": "#334155"}),
        dcc.Tabs(
            id="tabs",
            value="overview",
            vertical=True,
            children=[
                dcc.Tab(label="🏠 Overview", value="overview"),
                dcc.Tab(label="📈 Prévisions", value="forecast"),
                dcc.Tab(label="💡 Performances", value="metrics"),
                dcc.Tab(label="🎯 Précision", value="accuracy"),
                dcc.Tab(label="💶 Ventes", value="sales"),
                dcc.Tab(label="⚙️ Pipeline", value="pipeline"),
                dcc.Tab(label="KPI Pipeline", value="pipeline_kpi"),
                dcc.Tab(label="🏭 Production & Opérations", value="operations"),
                dcc.Tab(label="🍣 Recettes & Coûts", value="recipes_costs"),
            ],
            style={"marginTop": "20px"},
            colors={"border": "white", "primary": "#2563eb", "background": "#1e293b"}
        )
    ], style=sidebar_style),

    html.Div(id="tabs-content", style=content_style),
])

# ============================================================
# 🔁 Callbacks
# ============================================================
@app.callback(
    Output("tabs-content", "children"),
    Input("tabs", "value"),
    prevent_initial_call=False
)
def render_tab(tab):
    """Rend le contenu de l’onglet actif."""
    if tab == "overview":      return view_overview()
    if tab == "forecast":      return graph_forecast()
    if tab == "metrics":       return graph_metrics()
    if tab == "accuracy":      return graph_accuracy()
    if tab == "sales":         return graph_sales()
    if tab == "recipes_costs": return view_recipes_costs()
    if tab == "pipeline":      return graph_pipeline()
    if tab == "pipeline_kpi":  return kpi_pipeline()
    if tab == "operations":    return view_operations_redirect()
    return html.Div(f"⚙️ Section {tab} en cours de construction.", style={"color": "#64748b"})

@app.callback(
    Output("ops-status", "children"),
    Input("btn-open-ops", "n_clicks"),
    prevent_initial_call=True
)
def open_operations(n):
    if n:
        # macOS "open"; sous Linux utiliser xdg-open ; sous Windows "start"
        try:
            os.system("open http://127.0.0.1:8051")
        except Exception:
            pass
        return "🧭 Module Opérations ouvert dans un nouvel onglet."
    return no_update

# ============================================================
# 🚀 Lancement
# ============================================================
if __name__ == "__main__":
    print("✅ Dashboard Global Délice’Go lancé sur http://127.0.0.1:8050")
    app.run(debug=True, port=8050)
