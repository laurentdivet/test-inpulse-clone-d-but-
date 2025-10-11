#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================
🏭 Dashboard Opérations — Délice’Go / Inpulse-AI Clone
-------------------------------------------------------------
Onglets :
  • 🧂 Ingrédients (usage, coût, catégories)
  • 🍣 Recettes (coûts, top, part de coût)
  • 📦 Inventaire (valeur stock)
  • 🤝 Fournisseurs (commandes, dépenses)
  • 🧮 Vue Globale (totaux & par catégorie)
Exports CSV/PDF par onglet.
=============================================================
"""

import os
from datetime import datetime

import pandas as pd
import dash
from dash import dcc, html, no_update
from dash.dependencies import Input, Output, State
import plotly.express as px
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from dotenv import load_dotenv
import dash_bootstrap_components as dbc

# PDF export
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

# ============================================================
# ⚙️ Connexion MySQL & env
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
    """Charge une vue SQL → DataFrame (cols en lowercase)."""
    try:
        df = pd.read_sql(f"SELECT * FROM {view_name}", engine)
        df.columns = [c.lower() for c in df.columns]
        return df
    except Exception as e:
        print(f"⚠️ Erreur chargement {view_name}: {e}")
        return pd.DataFrame()

def kpi_card(title: str, value, color="#0ea5e9"):
    return html.Div([
        html.H4(title, style={"color": "#334155", "marginBottom": "6px"}),
        html.H2(value, style={"color": color, "fontWeight": "700", "margin": "0"})
    ], style={
        "flex": "1",
        "margin": "10px",
        "padding": "16px 18px",
        "borderRadius": "12px",
        "backgroundColor": "white",
        "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
        "textAlign": "center",
        "minWidth": "200px"
    })

def btn_bar(ids: list[tuple[str,str]]):
    return html.Div([
        html.Span("Exports :", style={"marginRight": "10px", "fontWeight": "600"}),
        *[
            html.Button(label, id=btn_id, n_clicks=0,
                        style={"marginRight": "8px", "padding": "8px 12px",
                               "borderRadius": "8px", "border": "none",
                               "background": color, "color": "white", "cursor": "pointer"})
            for btn_id, label, color in [
                (ids[0][0], ids[0][1], "#0ea5e9"),
                (ids[1][0], ids[1][1], "#14b8a6"),
            ]
        ]
    ], style={"textAlign": "right", "marginBottom": "10px"})

def safe_num(series: pd.Series, nd=2) -> float:
    try:
        v = pd.to_numeric(series, errors="coerce").fillna(0).sum()
        return round(float(v), nd)
    except Exception:
        return 0.0

# ============================================================
# 🧂 Onglet — Ingrédients
#   Vue SQL recommandée : dashboard_ingredients_usage
#   Colonnes attendues (robuste) :
#     ingredient_id, ingredient_name, total_quantity_used, total_cost, cost_share_pct
# ============================================================
def tab_ingredients():
    df = load_view("dashboard_ingredients_usage")
    if df.empty:
        return html.Div("⚠️ Aucune donnée d’ingrédient disponible.", style={"color": "red"})

    # Sécuriser types
    for c in ["total_quantity_used", "total_cost", "cost_share_pct"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

    total_ingredients = len(df)
    total_cost = safe_num(df.get("total_cost", pd.Series(dtype=float)))
    avg_cost = round((df["total_cost"].mean() if "total_cost" in df else 0) or 0, 2)
    top_ing = df.sort_values("total_cost", ascending=False).head(1)
    top_name = top_ing["ingredient_name"].iloc[0] if not top_ing.empty else "—"

    kpis = html.Div([
        kpi_card("🧂 Ingrédients référencés", total_ingredients),
        kpi_card("💶 Coût cumulé", f"{total_cost:.2f} €"),
        kpi_card("⚖️ Coût moyen / ingrédient", f"{avg_cost:.2f} €"),
        kpi_card("🥇 Ingrédient n°1 (coût)", top_name),
    ], style={"display": "flex", "flexWrap": "wrap", "justifyContent": "space-between"})

    # Graphs
    fig_top10 = px.bar(
        df.sort_values("total_cost", ascending=False).head(10),
        x="ingredient_name", y="total_cost",
        title="Top 10 ingrédients par coût total",
        text="total_cost"
    )
    fig_top10.update_traces(texttemplate="%{text:.2f} €", textposition="outside")
    fig_top10.update_layout(template="plotly_white", xaxis_tickangle=-30)

    # Si on a cost_share_pct
    right_graph = html.Div("—")
    if "cost_share_pct" in df.columns:
        fig_share = px.pie(
            df.sort_values("total_cost", ascending=False).head(8),
            names="ingredient_name", values="cost_share_pct",
            title="Part du coût total par ingrédient (%)", hole=0.45
        )
        fig_share.update_layout(template="plotly_white")
        right_graph = dcc.Graph(figure=fig_share)

    exports = btn_bar([("btn-ing-csv", "⬇️ CSV"), ("btn-ing-pdf", "📄 PDF")])
    status = html.Div(id="status-ing", style={"textAlign": "center", "color": "#2563eb", "marginBottom": "10px"})

    return html.Div([
        html.H2("🧂 Ingrédients — Usage & Coûts", style={"textAlign": "center"}),
        exports, status,
        kpis,
        html.Div([
            html.Div(dcc.Graph(figure=fig_top10), style={"flex": "1", "minWidth": "380px"}),
            html.Div(right_graph, style={"flex": "1", "minWidth": "380px"})
        ], style={"display": "flex", "gap": "20px", "flexWrap": "wrap", "marginTop": "20px"})
    ])

# ============================================================
# 🍣 Onglet — Recettes
#   Vue : dashboard_recipes_costs_overview
#   Colonnes : recipe_id, recipe_name, total_cost, avg_ingredient_cost, ingredient_count, cost_share_pct
# ============================================================
def tab_recipes():
    df = load_view("dashboard_recipes_costs_overview")
    if df.empty:
        return html.Div("⚠️ Aucune donnée de recette disponible.", style={"color": "red"})

    for c in ["total_cost", "avg_ingredient_cost", "cost_share_pct", "ingredient_count"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

    total_recipes = len(df)
    total_cost = df["total_cost"].sum() if "total_cost" in df else 0
    avg_cost = df["avg_ingredient_cost"].mean() if "avg_ingredient_cost" in df else 0
    avg_ings = df["ingredient_count"].mean() if "ingredient_count" in df else 0

    kpis = html.Div([
        kpi_card("🍱 Recettes totales", total_recipes),
        kpi_card("💰 Coût total cumulé", f"{total_cost:.2f} €"),
        kpi_card("⚖️ Coût moyen ingrédient", f"{avg_cost:.2f} €"),
        kpi_card("🥣 Ingrédients moyens/recette", f"{avg_ings:.1f}")
    ], style={"display": "flex", "flexWrap": "wrap", "justifyContent": "space-between"})

    fig_pie = px.pie(
        df, names="recipe_name", values="total_cost",
        title="Répartition du coût total par recette", hole=0.45
    )
    fig_pie.update_layout(template="plotly_white")

    top5 = df.sort_values("total_cost", ascending=False).head(5)
    fig_bar = px.bar(
        top5, x="total_cost", y="recipe_name", orientation="h",
        title="Top 5 recettes par coût total", text="total_cost", color="total_cost"
    )
    fig_bar.update_traces(texttemplate="%{text:.2f} €", textposition="outside")
    fig_bar.update_layout(template="plotly_white", yaxis={"categoryorder": "total ascending"})

    exports = btn_bar([("btn-rec-csv", "⬇️ CSV"), ("btn-rec-pdf", "📄 PDF")])
    status = html.Div(id="status-rec", style={"textAlign": "center", "color": "#2563eb", "marginBottom": "10px"})

    return html.Div([
        html.H2("🍣 Recettes — Coûts de production", style={"textAlign": "center"}),
        exports, status,
        kpis,
        html.Div([
            html.Div(dcc.Graph(figure=fig_pie), style={"flex": "1", "minWidth": "380px"}),
            html.Div(dcc.Graph(figure=fig_bar), style={"flex": "1", "minWidth": "380px"})
        ], style={"display": "flex", "gap": "20px", "flexWrap": "wrap", "marginTop": "20px"})
    ])

# ============================================================
# 📦 Onglet — Inventaire
#   Vue : dashboard_inventory_overview
#   Colonnes (selon ta vue) : inventory_id, menu_item_id, product_name, current_stock, unit_price, stock_value, last_update
# ============================================================
def tab_inventory():
    df = load_view("dashboard_inventory_overview")
    if df.empty:
        return html.Div("⚠️ Pas de données d’inventaire.", style={"color": "red"})

    for c in ["current_stock", "unit_price", "stock_value"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

    total_items = len(df)
    total_value = df.get("stock_value", pd.Series(dtype=float)).sum() if "stock_value" in df else (df.get("current_stock", pd.Series(0))*df.get("unit_price", pd.Series(0))).sum()

    kpis = html.Div([
        kpi_card("📦 Articles en stock", total_items),
        kpi_card("💶 Valeur totale de stock", f"{float(total_value):.2f} €"),
    ], style={"display": "flex", "flexWrap": "wrap", "justifyContent": "space-between"})

    top10 = df.sort_values("stock_value", ascending=False).head(10) if "stock_value" in df else df.head(10)
    fig = px.bar(
        top10,
        x="product_name" if "product_name" in df.columns else "menu_item_id",
        y="stock_value" if "stock_value" in df.columns else "current_stock",
        title="Top stock par valeur" if "stock_value" in df.columns else "Top stock (quantité)",
        text="stock_value" if "stock_value" in df.columns else None
    )
    fig.update_layout(template="plotly_white", xaxis_tickangle=-25)

    exports = btn_bar([("btn-inv-csv", "⬇️ CSV"), ("btn-inv-pdf", "📄 PDF")])
    status = html.Div(id="status-inv", style={"textAlign": "center", "color": "#2563eb", "marginBottom": "10px"})

    return html.Div([
        html.H2("📦 Inventaire — Valeur de stock", style={"textAlign": "center"}),
        exports, status,
        kpis,
        dcc.Graph(figure=fig)
    ])

# ============================================================
# 🤝 Onglet — Fournisseurs
#   Vue : dashboard_suppliers_overview
#   Colonnes : supplier_id, supplier_name, total_orders, total_spent, avg_order_amount, last_order_date
# ============================================================
def tab_suppliers():
    df = load_view("dashboard_suppliers_overview")
    if df.empty:
        return html.Div("⚠️ Pas de données fournisseurs.", style={"color": "red"})

    for c in ["total_orders", "total_spent", "avg_order_amount"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

    total_suppliers = len(df)
    total_orders = df.get("total_orders", pd.Series(dtype=float)).sum()
    total_spent = df.get("total_spent", pd.Series(dtype=float)).sum()

    kpis = html.Div([
        kpi_card("🤝 Fournisseurs actifs", total_suppliers),
        kpi_card("🧾 Commandes totales", int(total_orders)),
        kpi_card("💶 Dépenses cumulées", f"{float(total_spent):.2f} €"),
    ], style={"display": "flex", "flexWrap": "wrap", "justifyContent": "space-between"})

    top = df.sort_values("total_spent", ascending=False).head(10) if "total_spent" in df.columns else df.head(10)
    fig = px.bar(
        top, x="supplier_name", y="total_spent",
        title="Top fournisseurs par dépenses",
        text="total_spent"
    )
    fig.update_traces(texttemplate="%{text:.2f} €", textposition="outside")
    fig.update_layout(template="plotly_white", xaxis_tickangle=-25)

    exports = btn_bar([("btn-sup-csv", "⬇️ CSV"), ("btn-sup-pdf", "📄 PDF")])
    status = html.Div(id="status-sup", style={"textAlign": "center", "color": "#2563eb", "marginBottom": "10px"})

    return html.Div([
        html.H2("🤝 Fournisseurs — Commandes & Dépenses", style={"textAlign": "center"}),
        exports, status,
        kpis,
        dcc.Graph(figure=fig)
    ])

# ============================================================
# 🧮 Onglet — Vue Globale Opérations
#   Vues : dashboard_operations_totals, dashboard_operations_by_category
# ============================================================
def tab_operations_overview():
    totals = load_view("dashboard_operations_totals")
    bycat  = load_view("dashboard_operations_by_category")

    if totals.empty and bycat.empty:
        return html.Div("⚠️ Aucune donnée consolidée.", style={"color": "red"})

    # KPIs (sécurisés)
    tv = totals.get("total_stock_value", pd.Series([0])).iloc[0] if "total_stock_value" in totals.columns and not totals.empty else 0
    tso = totals.get("total_supplier_orders", pd.Series([0])).iloc[0] if "total_supplier_orders" in totals.columns and not totals.empty else 0
    tss = totals.get("total_spent_suppliers", pd.Series([0])).iloc[0] if "total_spent_suppliers" in totals.columns and not totals.empty else 0
    tic = totals.get("total_ingredients_cost", pd.Series([0])).iloc[0] if "total_ingredients_cost" in totals.columns and not totals.empty else 0
    tr  = totals.get("total_recipes", pd.Series([0])).iloc[0] if "total_recipes" in totals.columns and not totals.empty else 0
    arc = totals.get("avg_recipe_cost", pd.Series([0])).iloc[0] if "avg_recipe_cost" in totals.columns and not totals.empty else 0

    kpis = html.Div([
        kpi_card("💶 Valeur Stock", f"{float(tv or 0):.2f} €"),
        kpi_card("🧾 Cmd Fournisseurs", int(tso or 0)),
        kpi_card("💸 Dépenses Fournisseurs", f"{float(tss or 0):.2f} €"),
        kpi_card("🧂 Coût ingrédients", f"{float(tic or 0):.2f} €"),
        kpi_card("🍱 Recettes", int(tr or 0)),
        kpi_card("⚖️ Coût moyen recette", f"{float(arc or 0):.2f} €"),
    ], style={"display": "flex", "flexWrap": "wrap", "justifyContent": "space-between"})

    # Graph par catégorie si dispo
    graph = html.Div("—")
    if not bycat.empty and "total_cost" in bycat.columns:
        for c in ["total_cost", "cost_share_pct"]:
            bycat[c] = pd.to_numeric(bycat[c], errors="coerce").fillna(0)

        fig = px.bar(
            bycat.sort_values("total_cost", ascending=False),
            x="category" if "category" in bycat.columns else bycat.index.astype(str),
            y="total_cost",
            title="Coûts par catégorie d’ingrédients",
            text="total_cost",
            color="total_cost",
            color_continuous_scale="Blues"
        )
        fig.update_traces(texttemplate="%{text:.2f} €", textposition="outside")
        fig.update_layout(template="plotly_white", xaxis_tickangle=-25)
        graph = dcc.Graph(figure=fig)

    exports = btn_bar([("btn-op-csv", "⬇️ CSV"), ("btn-op-pdf", "📄 PDF")])
    status = html.Div(id="status-op", style={"textAlign": "center", "color": "#2563eb", "marginBottom": "10px"})

    return html.Div([
        html.H2("🧮 Vue Globale — Opérations", style={"textAlign": "center"}),
        exports, status,
        kpis,
        graph
    ])

# ============================================================
# 📤 Exports — Helpers
# ============================================================
def export_csv(df: pd.DataFrame, prefix: str) -> str:
    path = os.path.join(EXPORT_DIR, f"{prefix}_{datetime.now():%Y-%m-%d_%H-%M}.csv")
    df.to_csv(path, index=False)
    return path

def export_pdf(title: str, headers: list[str], rows: list[list], prefix: str) -> str:
    path = os.path.join(EXPORT_DIR, f"{prefix}_{datetime.now():%Y-%m-%d_%H-%M}.pdf")
    doc = SimpleDocTemplate(path)
    styles = getSampleStyleSheet()
    story = [Paragraph(title, styles["Title"]), Spacer(1, 12)]
    table = Table([headers] + rows, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story += [table]
    doc.build(story)
    return path

# ============================================================
# 🎨 Layout Dash
# ============================================================
app = dash.Dash(
    __name__,
    suppress_callback_exceptions=True,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
)
app.title = "Délice’Go — Opérations"

sidebar_style = {
    "position": "fixed",
    "left": "0",
    "top": "0",
    "bottom": "0",
    "width": "260px",
    "backgroundColor": "#0f172a",
    "padding": "26px 12px",
    "color": "white",
}
content_style = {
    "marginLeft": "280px",
    "padding": "20px 36px",
    "backgroundColor": "#f8fafc",
    "minHeight": "100vh",
}

app.layout = html.Div([
    html.Div([
        html.H2("Délice’Go — Opérations", style={"textAlign": "center", "fontWeight": "700"}),
        html.Hr(style={"borderColor": "#334155"}),
        dcc.Tabs(
            id="tabs-op",
            value="ingredients",
            vertical=True,
            children=[
                dcc.Tab(label="🧂 Ingrédients", value="ingredients"),
                dcc.Tab(label="🍣 Recettes", value="recipes"),
                dcc.Tab(label="📦 Inventaire", value="inventory"),
                dcc.Tab(label="🤝 Fournisseurs", value="suppliers"),
                dcc.Tab(label="🧮 Vue Globale", value="overview"),
            ],
            style={"marginTop": "10px"},
            colors={"border": "white", "primary": "#2563eb", "background": "#0f172a"}
        )
    ], style=sidebar_style),
    html.Div(id="tabs-op-content", style=content_style)
])

# ============================================================
# 🔁 Callbacks — Rendu onglets
# ============================================================
@app.callback(
    Output("tabs-op-content", "children"),
    Input("tabs-op", "value"),
    prevent_initial_call=False
)
def render_tab(tab):
    if tab == "ingredients": return tab_ingredients()
    if tab == "recipes":     return tab_recipes()
    if tab == "inventory":   return tab_inventory()
    if tab == "suppliers":   return tab_suppliers()
    if tab == "overview":    return tab_operations_overview()
    return html.Div("⚙️ Onglet en cours de construction.", style={"color": "#64748b"})

# ============================================================
# 💾 Callbacks — Exports par onglet
# ============================================================
@app.callback(
    Output("status-ing", "children"),
    Input("btn-ing-csv", "n_clicks"),
    Input("btn-ing-pdf", "n_clicks"),
    prevent_initial_call=True
)
def export_ingredients(n_csv, n_pdf):
    ctx = dash.callback_context
    if not ctx.triggered: return no_update
    trig = ctx.triggered[0]["prop_id"].split(".")[0]
    df = load_view("dashboard_ingredients_usage")
    if df.empty: return "❌ Aucune donnée à exporter."

    try:
        if trig == "btn-ing-csv":
            p = export_csv(df, "ingredients_usage")
            return f"✅ CSV : {os.path.basename(p)}"
        else:
            headers = ["Ingrédient", "Qté utilisée", "Coût total (€)", "Part (%)"]
            rows = [
                [r.get("ingredient_name",""), f"{r.get('total_quantity_used',0):.2f}", f"{r.get('total_cost',0):.2f}", f"{r.get('cost_share_pct',0):.2f}"]
                for _, r in df.fillna(0).iterrows()
            ]
            p = export_pdf("Ingrédients — Usage & Coûts", headers, rows, "ingredients_usage")
            return f"✅ PDF : {os.path.basename(p)}"
    except Exception as e:
        return f"❌ Erreur export : {e}"

@app.callback(
    Output("status-rec", "children"),
    Input("btn-rec-csv", "n_clicks"),
    Input("btn-rec-pdf", "n_clicks"),
    prevent_initial_call=True
)
def export_recipes(n_csv, n_pdf):
    ctx = dash.callback_context
    if not ctx.triggered: return no_update
    trig = ctx.triggered[0]["prop_id"].split(".")[0]
    df = load_view("dashboard_recipes_costs_overview")
    if df.empty: return "❌ Aucune donnée à exporter."

    try:
        if trig == "btn-rec-csv":
            p = export_csv(df, "recipes_costs")
            return f"✅ CSV : {os.path.basename(p)}"
        else:
            headers = ["Recette", "Coût total (€)", "Coût ingréd. moyen (€)", "Nb ingrédients", "Part (%)"]
            rows = [
                [r.get("recipe_name",""), f"{r.get('total_cost',0):.2f}", f"{r.get('avg_ingredient_cost',0):.2f}", int(r.get("ingredient_count",0)), f"{r.get('cost_share_pct',0):.2f}"]
                for _, r in df.fillna(0).iterrows()
            ]
            p = export_pdf("Recettes — Coûts de production", headers, rows, "recipes_costs")
            return f"✅ PDF : {os.path.basename(p)}"
    except Exception as e:
        return f"❌ Erreur export : {e}"

@app.callback(
    Output("status-inv", "children"),
    Input("btn-inv-csv", "n_clicks"),
    Input("btn-inv-pdf", "n_clicks"),
    prevent_initial_call=True
)
def export_inventory(n_csv, n_pdf):
    ctx = dash.callback_context
    if not ctx.triggered: return no_update
    trig = ctx.triggered[0]["prop_id"].split(".")[0]
    df = load_view("dashboard_inventory_overview")
    if df.empty: return "❌ Aucune donnée à exporter."

    try:
        if trig == "btn-inv-csv":
            p = export_csv(df, "inventory_overview")
            return f"✅ CSV : {os.path.basename(p)}"
        else:
            # colonnes souples
            name_col = "product_name" if "product_name" in df.columns else ("menu_item_id" if "menu_item_id" in df.columns else "inventory_id")
            headers = ["Produit", "Stock", "PU (€)", "Valeur (€)"]
            rows = [
                [
                    str(r.get(name_col,"")),
                    f"{r.get('current_stock',0):.2f}",
                    f"{r.get('unit_price',0):.2f}",
                    f"{r.get('stock_value',0):.2f}"
                ]
                for _, r in df.fillna(0).iterrows()
            ]
            p = export_pdf("Inventaire — Valeur de stock", headers, rows, "inventory_overview")
            return f"✅ PDF : {os.path.basename(p)}"
    except Exception as e:
        return f"❌ Erreur export : {e}"

@app.callback(
    Output("status-sup", "children"),
    Input("btn-sup-csv", "n_clicks"),
    Input("btn-sup-pdf", "n_clicks"),
    prevent_initial_call=True
)
def export_suppliers(n_csv, n_pdf):
    ctx = dash.callback_context
    if not ctx.triggered: return no_update
    trig = ctx.triggered[0]["prop_id"].split(".")[0]
    df = load_view("dashboard_suppliers_overview")
    if df.empty: return "❌ Aucune donnée à exporter."

    try:
        if trig == "btn-sup-csv":
            p = export_csv(df, "suppliers_overview")
            return f"✅ CSV : {os.path.basename(p)}"
        else:
            headers = ["Fournisseur", "Commandes", "Dépensé (€)", "Moy. commande (€)", "Dernière commande"]
            rows = [
                [
                    r.get("supplier_name",""),
                    int(r.get("total_orders",0)),
                    f"{r.get('total_spent',0):.2f}",
                    f"{r.get('avg_order_amount',0):.2f}",
                    str(r.get("last_order_date","") or "")
                ]
                for _, r in df.fillna(0).iterrows()
            ]
            p = export_pdf("Fournisseurs — Commandes & Dépenses", headers, rows, "suppliers_overview")
            return f"✅ PDF : {os.path.basename(p)}"
    except Exception as e:
        return f"❌ Erreur export : {e}"

@app.callback(
    Output("status-op", "children"),
    Input("btn-op-csv", "n_clicks"),
    Input("btn-op-pdf", "n_clicks"),
    prevent_initial_call=True
)
def export_ops(n_csv, n_pdf):
    ctx = dash.callback_context
    if not ctx.triggered: return no_update
    trig = ctx.triggered[0]["prop_id"].split(".")[0]

    totals = load_view("dashboard_operations_totals")
    bycat  = load_view("dashboard_operations_by_category")

    try:
        if trig == "btn-op-csv":
            # concat et export
            path1 = export_csv(totals, "operations_totals") if not totals.empty else None
            path2 = export_csv(bycat,  "operations_by_category") if not bycat.empty else None
            parts = []
            if path1: parts.append(os.path.basename(path1))
            if path2: parts.append(os.path.basename(path2))
            return "✅ CSV : " + (", ".join(parts) if parts else "aucun fichier (données vides)")
        else:
            # PDF simple : totals et bycat
            title = "Vue Globale — Opérations"
            headers = []
            rows = []
            if not totals.empty:
                t = totals.iloc[0].to_dict()
                headers = ["Valeur Stock (€)","Cmd Fourn.","Dépensé Fourn. (€)","Coût ingrédients (€)","Recettes","Coût moy. recette (€)"]
                rows = [[
                    f"{float(t.get('total_stock_value',0) or 0):.2f}",
                    int(t.get("total_supplier_orders",0) or 0),
                    f"{float(t.get('total_spent_suppliers',0) or 0):.2f}",
                    f"{float(t.get('total_ingredients_cost',0) or 0):.2f}",
                    int(t.get("total_recipes",0) or 0),
                    f"{float(t.get('avg_recipe_cost',0) or 0):.2f}",
                ]]
            elif not bycat.empty:
                headers = ["Catégorie", "Coût total (€)", "Part (%)", "Nb ingrédients", "Dernière MAJ"]
                rows = [
                    [r.get("category",""), f"{r.get('total_cost',0):.2f}", f"{r.get('cost_share_pct',0):.2f}", int(r.get("ingredient_count",0)), str(r.get("last_update","") or "")]
                    for _, r in bycat.fillna(0).iterrows()
                ]
            else:
                return "❌ Rien à exporter."

            p = export_pdf(title, headers, rows, "operations_overview")
            return f"✅ PDF : {os.path.basename(p)}"
    except Exception as e:
        return f"❌ Erreur export : {e}"

# ============================================================
# 🚀 Lancement
# ============================================================
if __name__ == "__main__":
    print("✅ Dashboard Opérations Délice’Go lancé sur http://127.0.0.1:8051")
    app.run(debug=True, port=8051)
