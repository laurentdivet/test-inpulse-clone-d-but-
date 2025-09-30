import os
import mysql.connector
import pandas as pd
import plotly.graph_objects as go

# === Connexion MySQL ===
conn = mysql.connector.connect(
    host="localhost",
    user="inpulse_app",
    password="TON_PASSWORD",  # mets ton vrai mot de passe MySQL
    database="inpulse"
)

# Charger toutes les granularités depuis dashboard_all
query = """
    SELECT period, granularity, menu_item, real_quantity, real_revenue,
           predicted_quantity, predicted_revenue, food_cost, gross_margin
    FROM dashboard_all
"""
df = pd.read_sql(query, conn)
conn.close()

# === Normaliser les dates ===
df["period"] = pd.to_datetime(df["period"])

# === Menus disponibles ===
menu_items = df["menu_item"].unique()
granularities = ["daily", "weekly", "monthly"]

# === Créer une figure interactive ===
fig = go.Figure()

# Ajouter une trace par plat et granularité
for menu in menu_items:
    for g in granularities:
        sub = df[(df["menu_item"] == menu) & (df["granularity"] == g)]
        fig.add_trace(go.Scatter(
            x=sub["period"], y=sub["real_revenue"],
            mode="lines+markers",
            name=f"{menu} ({g})",
            visible=False
        ))

# === Créer les boutons de filtre ===
buttons = []

# Un bouton par plat
for i, menu in enumerate(menu_items):
    for g in granularities:
        visible = [False] * len(fig.data)
        # Activer uniquement la trace correspondant au plat + granularité
        idx = list(menu_items).index(menu) * len(granularities) + granularities.index(g)
        visible[idx] = True
        buttons.append(dict(
            label=f"{menu} ({g})",
            method="update",
            args=[{"visible": visible},
                  {"title": f"Évolution CA réel pour {menu} ({g})"}]
        ))

# === Ajouter menu déroulant ===
fig.update_layout(
    updatemenus=[
        dict(
            buttons=buttons,
            direction="down",
            showactive=True,
            x=0.1, y=1.15,
            xanchor="left", yanchor="top"
        )
    ],
    title="📊 Dashboard interactif (CA réel, filtres par plat & granularité)",
    xaxis_title="Période",
    yaxis_title="CA Réel (€)",
    height=700,
    width=1200
)

# === Sauvegarder ===
os.makedirs("data/forecasts/plots", exist_ok=True)
fig.write_html("data/forecasts/plots/dashboard_interactif.html")

print("✅ Dashboard interactif généré : data/forecasts/plots/dashboard_interactif.html")
