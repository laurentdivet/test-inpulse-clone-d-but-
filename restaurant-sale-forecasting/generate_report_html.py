import pandas as pd
import joblib
from datetime import datetime, timedelta
import os
import json
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# === 1. Charger le modèle et les colonnes ===
model = joblib.load("models/sales_forecast_model.pkl")
print("✅ Modèle chargé.")

with open("models/feature_cols.json", "r") as f:
    feature_cols = json.load(f)
print(f"📋 Colonnes attendues par le modèle : {feature_cols}")

# === 2. Charger les données historiques ===
df = pd.read_csv("data/dataset_sales.csv")
if "menu_item" not in df.columns:
    raise ValueError("❌ La colonne 'menu_item' est manquante dans dataset_sales.csv")

# Catégories uniques (menu_items)
menu_items = df["menu_item"].astype("category").cat.categories.tolist()
print(f"🍽️ Menu items trouvés : {menu_items}")

# === 3. Charger les prévisions météo futures ===
weather_file = "data/weather/daily_weather.csv"
if not os.path.exists(weather_file):
    raise ValueError("❌ Aucune prévision météo trouvée. Exécute d'abord fetch_weather.py")

weather = pd.read_csv(weather_file, parse_dates=["date"])
weather["date"] = pd.to_datetime(weather["date"]).dt.date

# === 4. Définir les horizons de prévision ===
horizons = [7, 15, 30]
results = {}

for n_days in horizons:
    print(f"\n⏳ Génération des prévisions pour {n_days} jours...")

    # Générer les dates futures
    start_date = datetime.today().date()
    future_dates = [start_date + timedelta(days=i) for i in range(1, n_days + 1)]

    all_preds = []

    for menu in menu_items:
        future_df = pd.DataFrame({"order_date": future_dates})
        future_df["day_of_week"] = pd.to_datetime(future_df["order_date"]).dt.dayofweek
        future_df["month"] = pd.to_datetime(future_df["order_date"]).dt.month
        future_df["day_of_month"] = pd.to_datetime(future_df["order_date"]).dt.day
        future_df["is_weekend"] = future_df["day_of_week"].isin([5, 6]).astype(int)

        # Encodage menu_item
        mapping = {cat: code for code, cat in enumerate(menu_items)}
        future_df["menu_item"] = mapping[menu]

        # Hypothèses simples
        future_df["quantity"] = 1
        future_df["source_system"] = 0  # valeur neutre

        # Fusionner avec météo
        future_df["date"] = future_df["order_date"]
        merged = future_df.merge(weather, left_on="date", right_on="date", how="left")

        # Ajouter colonne jour férié (par défaut 0 ici)
        merged["is_holiday"] = 0

        # Remplir les colonnes météo si absentes
        for col in ["temp", "humidity", "rain"]:
            if col not in merged.columns:
                merged[col] = 0

        # Recréer exactement les features attendues
        X_future = merged.reindex(columns=feature_cols, fill_value=0)

        # Prédiction
        y_pred = model.predict(X_future)
        merged["predicted_total"] = y_pred
        merged["menu_item"] = menu  # remettre nom lisible

        all_preds.append(
            merged[["order_date", "menu_item", "predicted_total", "temp", "humidity", "rain"]]
        )

    # Concaténer toutes les prévisions
    forecast_df = pd.concat(all_preds, ignore_index=True)
    results[n_days] = forecast_df

    # Sauvegarde CSV
    os.makedirs("data/forecasts", exist_ok=True)
    output_file = f"data/forecasts/predictions_{n_days}d.csv"
    forecast_df.to_csv(output_file, index=False)
    print(f"📁 Prévisions sauvegardées dans {output_file}")

    # Sauvegarde PNG Matplotlib
    os.makedirs("data/forecasts/plots", exist_ok=True)
    plt.figure(figsize=(10, 6))
    for menu in menu_items:
        subset = forecast_df[forecast_df["menu_item"] == menu]
        plt.plot(subset["order_date"], subset["predicted_total"], marker="o", label=menu)
    plt.title(f"Prévisions des ventes ({n_days} jours)")
    plt.xlabel("Date")
    plt.ylabel("CA prédit (€)")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.savefig(f"data/forecasts/plots/forecast_{n_days}d.png", dpi=150, bbox_inches="tight")
    plt.close()

# === 5. Créer un dashboard interactif unique avec Plotly ===
print("\n🌐 Génération du dashboard interactif...")

fig = make_subplots(rows=1, cols=1)

# Un trace par horizon + menu
for i, n_days in enumerate(horizons):
    forecast_df = results[n_days]
    for menu in menu_items:
        subset = forecast_df[forecast_df["menu_item"] == menu]
        trace = go.Scatter(
            x=subset["order_date"],
            y=subset["predicted_total"],
            mode="lines+markers",
            name=f"{menu} ({n_days}j)",
            visible=(i == 0)  # seul 7j visible par défaut
        )
        fig.add_trace(trace)

# Boutons pour basculer horizon
buttons = []
for i, n_days in enumerate(horizons):
    visible = [False] * len(fig.data)
    for j in range(i * len(menu_items), (i + 1) * len(menu_items)):
        visible[j] = True
    buttons.append(dict(label=f"{n_days} jours", method="update", args=[{"visible": visible}]))

fig.update_layout(
    updatemenus=[dict(active=0, buttons=buttons, x=0.1, y=1.15, xanchor="left", yanchor="top")],
    title="📊 Dashboard prévisions des ventes (avec météo)",
    xaxis_title="Date",
    yaxis_title="CA prédit (€)",
    legend_title="Plats"
)

# Sauvegarde du dashboard interactif
dashboard_file = "data/forecasts/plots/dashboard_forecasts.html"
fig.write_html(dashboard_file)
print(f"✅ Dashboard interactif sauvegardé dans {dashboard_file}")

# === 6. Aperçu console ===
print("\n✅ Exemple de prévisions (7 jours) :")
print(results[7].head(15))
