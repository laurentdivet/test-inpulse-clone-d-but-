import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
import holidays

# === 1. Charger les variables d’environnement ===
load_dotenv(dotenv_path=".env")
database_url = os.getenv("DATABASE_URL")

if not database_url:
    print("❌ ERREUR : DATABASE_URL n’est pas défini dans .env")
    exit(1)

engine = create_engine(database_url)

# === 2. Extraction des ventes ===
print("🔄 Extraction des ventes depuis sales_fact...")
query_sales = """
SELECT 
    id,
    order_id,
    source_system,
    customer_id,
    menu_item,
    quantity,
    total,
    order_date,
    is_fake
FROM sales_fact
WHERE is_fake = 0
ORDER BY order_date;
"""
df = pd.read_sql(query_sales, engine)

if df.empty:
    print("⚠️ Aucun enregistrement trouvé (sales_fact est vide).")
    exit(0)

print(f"✅ {len(df)} ventes réelles extraites")

# === 3. Feature engineering temporel ===
df["order_date"] = pd.to_datetime(df["order_date"])
df["day_of_week"] = df["order_date"].dt.dayofweek
df["month"] = df["order_date"].dt.month
df["year"] = df["order_date"].dt.year
df["day_of_month"] = df["order_date"].dt.day
df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)

# === 4. Ajouter les jours fériés (France) ===
fr_holidays = holidays.France()
df["is_holiday"] = df["order_date"].dt.date.isin(fr_holidays).astype(int)

# === 5. Fusion avec la météo (depuis MySQL) ===
print("🌦️ Extraction météo depuis weather_fact...")
query_weather = """
SELECT 
    date,
    temperature,
    precipitation,
    humidity,
    wind_speed,
    weather_desc
FROM weather_fact;
"""
weather = pd.read_sql(query_weather, engine)

# Harmoniser les dates
df["date"] = df["order_date"].dt.date
df = df.merge(weather, on="date", how="left")

print("🌦️ Données météo fusionnées au dataset")

# === 6. Sauvegarde du dataset détaillé ===
os.makedirs("data", exist_ok=True)
df.to_csv("data/dataset_sales.csv", index=False)
print("💾 Dataset détaillé exporté : data/dataset_sales.csv")

# === 7. Agrégation journalière ===
df_global = (
    df.groupby("date")
    .agg(
        total_sales=("total", "sum"),
        total_orders=("id", "count"),
        avg_temp=("temperature", "mean"),
        avg_humidity=("humidity", "mean"),
        total_rain=("precipitation", "sum"),
        avg_wind=("wind_speed", "mean"),
        holidays=("is_holiday", "max")
    )
    .reset_index()
)

df_global.to_csv("data/dataset_sales_global.csv", index=False)
print("💾 Dataset global exporté : data/dataset_sales_global.csv")

print("🎉 Préparation du dataset terminée !")
