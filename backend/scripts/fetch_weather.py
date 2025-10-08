#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
🌤️ Script : fetch_weather.py
--------------------------------------------------------------
Récupère les données météo actuelles et prévisions (5 à 7 jours)
depuis OpenWeather API et les sauvegarde dans :
    backend/exports/weather_forecast_<date>.csv

Étapes :
1️⃣ Chargement des variables d’environnement (.env)
2️⃣ Appel à l’API OpenWeather
3️⃣ Nettoyage et transformation en DataFrame
4️⃣ Sauvegarde du CSV + alias "weather_latest.csv"
5️⃣ Retourne un dict standard {"ok": True, "csv_path": "...", "row_count": ...}

⚙️ Utilisé comme première étape du pipeline avant prepare_dataset.py
==============================================================
"""

import os
import sys
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# ============================================================
# 🧩 Bloc d’en-tête standard
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ============================================================
# ⚙️ Chargement du fichier .env
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# Dossier d'export
EXPORTS_DIR = os.path.join(BACKEND_DIR, "exports")
os.makedirs(EXPORTS_DIR, exist_ok=True)

# ============================================================
# 🔑 Configuration API
# ============================================================
API_KEY = os.getenv("OPENWEATHER_API_KEY")
CITY = os.getenv("OPENWEATHER_CITY", "Bergerac,FR")
UNITS = os.getenv("OPENWEATHER_UNITS", "metric")
LANG = os.getenv("OPENWEATHER_LANG", "fr")

if not API_KEY:
    print("❌ Erreur : clé API OpenWeather manquante (OPENWEATHER_API_KEY).")
    sys.exit(1)

# ============================================================
# 🌤️ Appel API OpenWeather
# ============================================================
print(f"🌤️  Récupération météo pour {CITY}...")

url = (
    f"https://api.openweathermap.org/data/2.5/forecast"
    f"?q={CITY}&appid={API_KEY}&units={UNITS}&lang={LANG}"
)

try:
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    data = response.json()
except requests.exceptions.Timeout:
    print("❌ Erreur : délai d’attente dépassé lors de l’appel à OpenWeather.")
    sys.exit(1)
except requests.exceptions.RequestException as e:
    print(f"❌ Erreur de requête OpenWeather : {e}")
    sys.exit(1)
except Exception as e:
    print(f"💥 Erreur inattendue : {e}")
    sys.exit(1)

# Vérification de la structure
if "list" not in data or not data["list"]:
    print("⚠️  Aucune donnée météo disponible dans la réponse API.")
    sys.exit(0)

# ============================================================
# 🧮 Transformation en DataFrame
# ============================================================
rows = []
for entry in data["list"]:
    weather_info = entry.get("weather", [{}])[0]
    main_info = entry.get("main", {})
    wind_info = entry.get("wind", {})
    rain_info = entry.get("rain", {})
    clouds_info = entry.get("clouds", {})

    rows.append({
        "datetime": datetime.fromtimestamp(entry["dt"]),
        "temp": main_info.get("temp"),
        "feels_like": main_info.get("feels_like"),
        "humidity": main_info.get("humidity"),
        "pressure": main_info.get("pressure"),
        "rain_mm": rain_info.get("3h", 0.0),
        "wind_speed": wind_info.get("speed"),
        "wind_deg": wind_info.get("deg"),
        "clouds": clouds_info.get("all"),
        "weather_main": weather_info.get("main"),
        "weather_desc": weather_info.get("description"),
    })

df = pd.DataFrame(rows)

# Ajout infos de localisation
city_info = data.get("city", {})
df["city"] = city_info.get("name", CITY)
df["country"] = city_info.get("country", "")
df["timezone"] = city_info.get("timezone", "")

# ============================================================
# 💾 Sauvegarde CSV
# ============================================================
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
csv_path = os.path.join(EXPORTS_DIR, f"weather_forecast_{timestamp}.csv")
latest_path = os.path.join(EXPORTS_DIR, "weather_latest.csv")

df.to_csv(csv_path, index=False, encoding="utf-8")
df.to_csv(latest_path, index=False, encoding="utf-8")

# ============================================================
# 📊 Résumé console
# ============================================================
print(f"✅ Données météo sauvegardées : {csv_path}")
print(f"📎 Alias mis à jour : {latest_path}")
print(f"📈 {len(df)} enregistrements récupérés depuis OpenWeather.\n")

# ============================================================
# 🔁 Fonction main() pour pipeline
# ============================================================
def main() -> dict:
    """Fonction appelée depuis run_pipeline.py"""
    return {
        "ok": True,
        "csv_path": csv_path,
        "row_count": len(df),
        "city": CITY,
        "country": df["country"].iloc[0] if not df.empty else "",
    }

# ============================================================
# 🧪 Exécution directe (CLI)
# ============================================================
if __name__ == "__main__":
    try:
        result = main()
        print(f"📊 Résumé : {result['row_count']} lignes exportées → {result['csv_path']}")
    except KeyboardInterrupt:
        print("\n🛑 Interruption utilisateur.")
        sys.exit(130)
    except Exception as e:
        print(f"💥 Erreur critique : {e}")
        sys.exit(1)
