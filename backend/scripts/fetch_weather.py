#!/usr/bin/env python3
"""
Script : fetch_weather.py
-------------------------
Récupère les données météo actuelles et prévisions (7 jours)
depuis OpenWeather API et les sauvegarde dans exports/weather_forecast.csv.

⚙️ Utilisé comme première étape du pipeline (avant prepare_data.py)
"""

import os
import sys
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# === Préparer environnement ===
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

EXPORTS_DIR = os.path.join(BASE_DIR, "exports")
os.makedirs(EXPORTS_DIR, exist_ok=True)

# Charger les variables d’environnement
load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")
CITY = os.getenv("OPENWEATHER_CITY", "Bergerac,FR")
UNITS = os.getenv("OPENWEATHER_UNITS", "metric")

if not API_KEY:
    print("❌ Erreur : clé API OpenWeather manquante (OPENWEATHER_API_KEY).")
    sys.exit(1)

# === Appel API ===
print(f"🌤️ Récupération météo pour {CITY}...")

try:
    url = f"https://api.openweathermap.org/data/2.5/forecast?q={CITY}&appid={API_KEY}&units={UNITS}&lang=fr"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()
except Exception as e:
    print(f"❌ Erreur lors de l'appel API : {e}")
    sys.exit(1)

# === Transformation en DataFrame ===
rows = []
for entry in data.get("list", []):
    rows.append({
        "datetime": datetime.fromtimestamp(entry["dt"]),
        "temp": entry["main"]["temp"],
        "feels_like": entry["main"]["feels_like"],
        "humidity": entry["main"]["humidity"],
        "rain_mm": entry.get("rain", {}).get("3h", 0),
        "weather_main": entry["weather"][0]["main"],
        "weather_desc": entry["weather"][0]["description"],
        "wind_speed": entry["wind"]["speed"],
        "clouds": entry["clouds"]["all"],
    })

df = pd.DataFrame(rows)

# === Sauvegarde CSV ===
today = datetime.now().strftime("%Y-%m-%d")
csv_path = os.path.join(EXPORTS_DIR, f"weather_forecast_{today}.csv")
df.to_csv(csv_path, index=False)

print(f"✅ Données météo sauvegardées : {csv_path}")
print(f"📈 {len(df)} enregistrements récupérés depuis OpenWeather.")
