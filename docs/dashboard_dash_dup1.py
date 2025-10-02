import os
import mysql.connector
import pandas as pd
from dash import Dash, dcc, html, dash_table
import plotly.express as px

# === Connexion MySQL ===
conn = mysql.connector.connect(
    host="localhost",
    user="inpulse_app",
    password="TON_PASSWORD",  # remplace par ton mot de passe MySQL
    database="inpulse"
)

# Charger les données depuis la vue unifiée
query = """
    SELECT period, granularity, menu_item,
           real_quantity, real_revenue,
           predicted_quantity, predicted_revenue,
           food_cost, gross_margin
    FROM dashboard_all
"""
df = pd.read_sql(query, conn)
conn.close()

# Convertir dates
df["period"] = pd.to_datetime(df["period"])

# Liste des filtres
menu_items = df["menu_item"].unique()
granularities = df["granularity"].unique()

# === Application Dash ===
app = Dash(__name__)
app.title = "Dashboard Restaurant (Inpulse-like)"

app.layout = html.Div([
    html.H1("📊 Dashboard interactif Restaurant", style={"textAlign": "center"}),

    # Filtres
    html.Div([
        html.Label("Plat :"),
        dcc.Dropdown(
            id="menu-filter",
            options=[{"label": m, "value": m} for m in menu_items],
            value=menu_items[0],
            clearable=False
        ),
        html.Label("Granularité :"),
        dcc.Dropdown(
            id="granularity-filter",
            options=[{"label": g, "value": g} for g in granularities],
            value="monthly",
            clearable=False
        ),
    ], style={"display": "flex", "gap": "30px", "marginBottom": "20px"}),

    # Onglets
    dcc.Tabs(id="tabs", value="ca_reel", children=[
        dcc.Tab(label="CA Réel", value="ca_reel"),
        dcc.Tab(label="Prévisions CA", value="ca_pred"),
        dcc.Tab(label="Food Cost", value="food_cost"),
        dcc.Tab(label="Marge Brute", value="gross_margin"),
    ]),

    # Graph
    dcc.Graph(id="graph-output"),

    # Tableau récapitulatif
    html.Div(id="table-output", style={"marginTop": "30px"})
])

# === Callback dynamique ===
@app.callback(
    [dcc.Output("graph-output", "figure"),
     dcc.Output("table-output", "children")],
    [dcc.Input("menu-filter", "value"),
     dcc.Input("granularity-filter", "value"),
     dcc.Input("tabs", "value")]
)
def update_dashboard(selected_menu, selected_granularity, selected_tab):
    dff = df[(df["menu_item"] == selected_menu) & (df["granularity"] == selected_granularity)]

    # === Graphique ===
    if selected_tab == "ca_reel":
        fig = px.line(dff, x="period", y="real_revenue", title=f"CA Réel - {selected_menu} ({selected_granularity})")
    elif selected_tab == "ca_pred":
        fig = px.line(dff, x="period", y="predicted_revenue", title=f"Prévisions CA - {selected_menu} ({selected_granularity})")
    elif selected_tab == "food_cost":
        fig = px.line(dff, x="period", y="food_cost", title=f"Food Cost - {selected_menu} ({selected_granularity})")
    else:  # gross_margin
        fig = px.line(dff, x="period", y="gross_margin", title=f"Marge Brute - {selected_menu} ({selected_granularity})")

    fig.update_layout(xaxis_title="Période", yaxis_title="Valeur (€)", template="plotly_white")

    # === Tableau récapitulatif ===
    agg = dff.agg({
        "real_revenue": "sum",
        "predicted_revenue": "sum",
        "food_cost": "sum",
        "gross_margin": "sum"
    })

    real = agg["real_revenue"]
    pred = agg["predicted_revenue"]
    food = agg["food_cost"]
    margin = agg["gross_margin"]

    revenue_gap = real - pred
    revenue_gap_pct = (revenue_gap / pred * 100) if pred != 0 else None
    margin_pct = (margin / real * 100) if real != 0 else None

    table_data = [{
        "CA Réel (€)": round(real, 2),
        "CA Prévu (€)": round(pred, 2),
        "Écart (€)": round(revenue_gap, 2),
        "Écart (%)": f"{round(revenue_gap_pct, 1)}%" if revenue_gap_pct else "N/A",
        "Food Cost (€)": round(food, 2),
        "Marge Brute (€)": round(margin, 2),
        "Marge (%)": f"{round(margin_pct, 1)}%" if margin_pct else "N/A"
    }]

    table = dash_table.DataTable(
        columns=[{"name": col, "id": col} for col in table_data[0].keys()],
        data=table_data,
        style_cell={"textAlign": "center"},
        style_header={"fontWeight": "bold", "backgroundColor": "#f0f0f0"},
        style_table={"margin": "auto", "width": "80%"}
    )

    return fig, table


# === Lancement serveur ===
if __name__ == "__main__":
    app.run_server(debug=True)
