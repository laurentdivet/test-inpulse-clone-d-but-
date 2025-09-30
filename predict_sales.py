# predict_sales.py
from dotenv import load_dotenv
load_dotenv()
import os
import json
import argparse
from datetime import datetime, timedelta

import joblib
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import holidays
import mysql.connector

# === Arguments CLI ===
parser = argparse.ArgumentParser(description="Générer des prévisions de ventes")
parser.add_argument("--days", type=int, choices=[7, 15, 30], help="Horizon en jours (7, 15, 30)")
parser.add_argument("--all", action="store_true", help="Générer 7, 15 et 30 jours d’un coup")
parser.add_argument("--no-db", action="store_true", help="Ne pas insérer dans MySQL")
parser.add_argument("--no-plot", action="store_true", help="Ne pas générer les PNG/HTML")
parser.add_argument("--no-csv", action="store_true", help="Ne pas sauvegarder en CSV")
args = parser.parse_args()

# === Chemins et config ===
MODEL_PATH = "models/sales_forecast_model.pkl"
FEATS_PATH = "models/feature_cols.json"
DATASET_PATH = "data/dataset_sales.csv"
WEATHER_PATH = "data/weather/daily_weather.csv"
OUT_DIR = "data/forecasts"
PLOTS_DIR = os.path.join(OUT_DIR, "plots")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "inpulse_app")
DB_PASS = os.getenv("DB_PASS")
DB_NAME = os.getenv("DB_NAME", "inpulse")

# =============== 1) Charger modèle & features ===============
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("❌ Modèle introuvable. Lance d’abord train_model.py")
if not os.path.exists(FEATS_PATH):
    raise FileNotFoundError("❌ feature_cols.json introuvable. Lance d’abord train_model.py")

model = joblib.load(MODEL_PATH)
print("✅ Modèle chargé.")
with open(FEATS_PATH, "r") as f:
    feature_cols = json.load(f)
print(f"📋 Colonnes attendues par le modèle : {feature_cols}")

# =============== 2) Charger l’historique ventes + météo ===============
if not os.path.exists(DATASET_PATH):
    raise FileNotFoundError("❌ Dataset introuvable. Lance d’abord prepare_dataset.py")

hist = pd.read_csv(DATASET_PATH, parse_dates=["order_date"])
if "menu_item" not in hist.columns:
    raise ValueError("❌ 'menu_item' manquant dans dataset_sales.csv")

menu_items = hist["menu_item"].astype("category").cat.categories.tolist()
print(f"🍽️ Menu items trouvés : {menu_items}")

# Prix moyen par plat
price_per_item = (
    hist.groupby("menu_item")
    .apply(lambda g: g["total"].sum() / g["quantity"].sum() if g["quantity"].sum() > 0 else 1.0)
    .to_dict()
)

# Stats météo fallback (par mois)
monthly_weather = (
    hist.dropna(subset=["temp", "humidity", "rain"])
        .assign(month=lambda d: d["order_date"].dt.month)
        .groupby("month", as_index=False)
        .agg(temp=("temp", "median"),
             humidity=("humidity", "median"),
             rain=("rain", "median"))
)
if monthly_weather.empty:
    monthly_weather = pd.DataFrame({
        "month": list(range(1, 13)),
        "temp": [18.0]*12,
        "humidity": [60.0]*12,
        "rain": [0.0]*12
    })

# =============== 3) Charger météo future ===============
if not os.path.exists(WEATHER_PATH):
    raise FileNotFoundError("❌ Fichier météo introuvable. Lance d’abord fetch_weather.py")
weather = pd.read_csv(WEATHER_PATH, parse_dates=["date"]).sort_values("date")
print(f"🌦️ Jours météo disponibles : {len(weather)}")

today = datetime.today().date()

def build_future_weather(n_days: int) -> pd.DataFrame:
    """Combine météo réelle (si dispo) + météo synthétique (fallback) jusqu’à n_days."""
    real = weather[weather["date"].dt.date > today].head(n_days).copy()
    if len(real) >= n_days:
        real["source"] = "real"
        return real[["date", "temp", "humidity", "rain", "source"]]

    # Compléter avec synthétique
    missing = n_days - len(real)
    start = (real["date"].max().date() if not real.empty else today)
    synth_dates = [start + timedelta(days=i) for i in range(1, missing + 1)]

    synth = pd.DataFrame({"date": pd.to_datetime(synth_dates)})
    synth["month"] = synth["date"].dt.month
    synth = synth.merge(monthly_weather, on="month", how="left").drop(columns=["month"])
    synth["source"] = "synthetic"

    return pd.concat([
        real.assign(source="real"),
        synth.rename(columns={"temp": "temp", "humidity": "humidity", "rain": "rain"})
    ], ignore_index=True)[["date", "temp", "humidity", "rain", "source"]]

# =============== 4) Générer prévisions ===============
os.makedirs(OUT_DIR, exist_ok=True)
if not args.no_plot:
    os.makedirs(PLOTS_DIR, exist_ok=True)

fr_holidays = holidays.France()

if args.all:
    horizons = [7, 15, 30]
else:
    horizons = [args.days] if args.days else [7, 15, 30]

results = {}

for n_days in horizons:
    print(f"\n⏳ Génération des prévisions pour {n_days} jours...")
    future_weather = build_future_weather(n_days)
    n_real = (future_weather["source"] == "real").sum()
    if n_real < n_days:
        print(f"⚠️ Météo réelle: {n_real}/{n_days} — complétée avec médianes mensuelles.")

    all_preds = []
    for menu in menu_items:
        # Base temporelle
        future_df = pd.DataFrame({"order_date": future_weather["date"]})
        future_df["day_of_week"] = future_df["order_date"].dt.dayofweek
        future_df["month"] = future_df["order_date"].dt.month
        future_df["day_of_month"] = future_df["order_date"].dt.day
        future_df["is_weekend"] = future_df["day_of_week"].isin([5, 6]).astype(int)
        future_df["is_holiday"] = future_df["order_date"].dt.date.apply(lambda d: int(d in fr_holidays))

        # Encodage menu
        mapping = {cat: code for code, cat in enumerate(menu_items)}
        future_df["menu_item"] = mapping[menu]

        # Hypothèses neutres
        future_df["quantity"] = 1
        future_df["source_system"] = 0

        # Météo
        future_df["temp"] = future_weather["temp"].values
        future_df["humidity"] = future_weather["humidity"].values
        future_df["rain"] = future_weather["rain"].values

        # Recréer EXACTEMENT l’ordre des features
        X_future = future_df.reindex(columns=feature_cols, fill_value=0)

        # Prédire CA
        y_pred = model.predict(X_future)
        future_df["predicted_total"] = y_pred
        future_df["menu_item"] = menu

        # Convertir en quantité prédite
        avg_price = price_per_item.get(menu, 1.0)
        future_df["predicted_quantity"] = (future_df["predicted_total"] / avg_price).round().astype(int)

        all_preds.append(future_df[["order_date", "menu_item", "predicted_total", "predicted_quantity"]])

    forecast_df = pd.concat(all_preds, ignore_index=True) if all_preds else \
                  pd.DataFrame(columns=["order_date", "menu_item", "predicted_total", "predicted_quantity"])
    results[n_days] = forecast_df

    # === Insertion en base MySQL (sauf si --no-db) ===
    if not args.no_db and not forecast_df.empty:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME
        )
        cursor = conn.cursor()
        sql = """
        INSERT INTO predictions_fact (date, menu_item, predicted_quantity, predicted_total)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            predicted_quantity=VALUES(predicted_quantity),
            predicted_total=VALUES(predicted_total);
        """
        for _, row in forecast_df.iterrows():
            cursor.execute(sql, (
                row["order_date"].date(),
                row["menu_item"],
                int(row["predicted_quantity"]),
                float(row["predicted_total"])
            ))
        conn.commit()
        cursor.close()
        conn.close()
        print(f"💾 Prévisions {n_days} jours insérées dans predictions_fact")
    elif args.no_db:
        print("⚠️ Insertion en base MySQL désactivée (--no-db)")

    # === Sauvegarde CSV ===
    if not args.no_csv:
        out_csv = os.path.join(OUT_DIR, f"predictions_{n_days}d.csv")
        forecast_df.to_csv(out_csv, index=False)
        print(f"📁 Prévisions sauvegardées dans {out_csv}")
    else:
        print("⚠️ Sauvegarde CSV désactivée (--no-csv)")

    # === Sauvegarde PNG ===
    if not args.no_plot and not forecast_df.empty:
        plt.figure(figsize=(10, 6))
        for menu in menu_items:
            s = forecast_df[forecast_df["menu_item"] == menu]
            if not s.empty:
                plt.plot(s["order_date"], s["predicted_total"], marker="o", label=menu)
        plt.title(f"Prévisions des ventes ({n_days} jours)")
        plt.xlabel("Date")
        plt.ylabel("CA prédit (€)")
        plt.legend()
        plt.grid(True, linestyle="--", alpha=0.6)
        out_png = os.path.join(PLOTS_DIR, f"forecast_{n_days}d.png")
        plt.savefig(out_png, dpi=150, bbox_inches="tight")
        plt.close()

# =============== 5) Dashboard interactif Plotly ===============
if not args.no_plot and len(horizons) > 1:
    print("\n🌐 Génération du dashboard interactif...")
    fig = make_subplots(rows=1, cols=1)

    for i, n_days in enumerate(horizons):
        dfp = results[n_days]
        for menu in menu_items:
            s = dfp[dfp["menu_item"] == menu]
            fig.add_trace(go.Scatter(
                x=s["order_date"], y=s["predicted_total"],
                mode="lines+markers", name=f"{menu} ({n_days}j)",
                visible=(i == 0)
            ))

    buttons = []
    for i, n_days in enumerate(horizons):
        visible = [False] * len(fig.data)
        start, end = i * len(menu_items), (i + 1) * len(menu_items)
        for j in range(start, end):
            visible[j] = True
        buttons.append(dict(label=f"{n_days} jours", method="update", args=[{"visible": visible}]))

    fig.update_layout(
        updatemenus=[dict(active=0, buttons=buttons, x=0.1, y=1.15, xanchor="left", yanchor="top")],
        title="📊 Dashboard prévisions des ventes (météo réelle + fallback)",
        xaxis_title="Date", yaxis_title="CA prédit (€)", legend_title="Plats"
    )

    dashboard_file = os.path.join(PLOTS_DIR, "dashboard_forecasts.html")
    fig.write_html(dashboard_file)
    print(f"✅ Dashboard interactif sauvegardé dans {dashboard_file}")

# =============== 6) Exemple console ===============
if 7 in results and not results[7].empty:
    print("\n✅ Exemple de prévisions (7 jours) :")
    print(results[7].head(15))
