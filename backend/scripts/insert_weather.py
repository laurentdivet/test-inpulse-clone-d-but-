#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
🌦️ Script : insert_weather.py
--------------------------------------------------------------
Récupère les données météo actuelles depuis l’API OpenWeather
et les insère dans la table SQLAlchemy `weather_data`.

⚙️ Étapes :
1️⃣ Chargement des variables d’environnement (.env)
2️⃣ Requête API OpenWeather (endpoint /weather)
3️⃣ Transformation en dictionnaire normalisé
4️⃣ Insertion unique dans la base MySQL via SQLAlchemy

💡 Utilisation :
    PYTHONPATH=. python3 backend/scripts/insert_weather.py
==============================================================
"""

import os
import sys
import requests
from datetime import datetime
from dotenv import load_dotenv

# ============================================================
# 🧩 Bloc d’en-tête standard (anti-doublon & imports robustes)
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ============================================================
# ⚙️ Chargement des variables d’environnement
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
LOCATION = os.getenv("WEATHER_LOCATION", "Paris,FR")
UNITS = os.getenv("WEATHER_UNITS", "metric")
LANG = os.getenv("WEATHER_LANG", "fr")

if not OPENWEATHER_API_KEY:
    print("❌ Clé API OpenWeather manquante.")
    print("   ➜ Ajoute-la dans ton .env : OPENWEATHER_API_KEY=ta_cle_api")
    sys.exit(1)

# ============================================================
# 📦 Imports internes du backend
# ============================================================
try:
    from backend.db import SessionLocal
    from backend.models.weather_data import WeatherData
except ModuleNotFoundError as e:
    print(f"❌ Erreur d’import backend : {e}")
    print("💡 Vérifie ton PYTHONPATH ou l’emplacement du script.")
    sys.exit(1)

# ============================================================
# 🌤️ Récupération des données météo
# ============================================================
API_URL = "https://api.openweathermap.org/data/2.5/weather"

def fetch_weather_data(location: str) -> dict | None:
    """Récupère les données météo pour une localisation donnée."""
    params = {
        "q": location,
        "appid": OPENWEATHER_API_KEY,
        "units": UNITS,
        "lang": LANG,
    }

    print(f"🌦️  Récupération des données météo pour {location}...")

    try:
        response = requests.get(API_URL, params=params, timeout=15)
        response.raise_for_status()
    except requests.exceptions.Timeout:
        print("⏳ Erreur : délai d’attente dépassé pour OpenWeather API.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Erreur de requête API : {e}")
        return None
    except Exception as e:
        print(f"💥 Erreur inattendue : {e}")
        return None

    data = response.json()
    if "main" not in data or "weather" not in data:
        print("⚠️ Réponse API inattendue ou incomplète.")
        return None

    # Extraction normalisée
    main = data.get("main", {})
    wind = data.get("wind", {})
    rain = data.get("rain", {})
    weather_desc = data.get("weather", [{}])[0].get("description", "").capitalize()

    weather_info = {
        "date": datetime.utcnow().date(),
        "location": location,
        "temperature": main.get("temp"),
        "temp_min": main.get("temp_min"),
        "temp_max": main.get("temp_max"),
        "humidity": main.get("humidity"),
        "rain_mm": rain.get("1h") or rain.get("3h") or 0.0,
        "wind_speed": wind.get("speed", 0.0),
        "weather_desc": weather_desc,
        "created_at": datetime.utcnow(),
    }

    print(f"✅ Données récupérées : {weather_info}")
    return weather_info

# ============================================================
# 💾 Insertion en base de données
# ============================================================
def insert_weather_to_db(weather_info: dict) -> None:
    """Insère un enregistrement météo dans la base MySQL."""
    if not weather_info:
        print("⚠️ Aucune donnée météo à insérer.")
        return

    db = SessionLocal()
    try:
        existing = (
            db.query(WeatherData)
            .filter(
                WeatherData.date == weather_info["date"],
                WeatherData.location == weather_info["location"],
            )
            .first()
        )

        if existing:
            print(f"↔️ Données déjà présentes pour {weather_info['location']} ({weather_info['date']}).")
            return

        record = WeatherData(**weather_info)
        db.add(record)
        db.commit()
        print(f"🌤️ Données météo insérées pour {weather_info['location']} ({weather_info['date']}).")

    except Exception as e:
        db.rollback()
        print(f"❌ Erreur d’insertion en base : {e}")
    finally:
        db.close()

# ============================================================
# 🚀 Main CLI
# ============================================================
def main() -> dict:
    """Point d’entrée pour exécution standalone ou via pipeline."""
    weather = fetch_weather_data(LOCATION)
    if weather:
        insert_weather_to_db(weather)
        return {"ok": True, "location": LOCATION, "data": weather}
    else:
        return {"ok": False, "location": LOCATION, "error": "fetch_failed"}

# ============================================================
# 🧪 Exécution directe
# ============================================================
if __name__ == "__main__":
    try:
        result = main()
        if result["ok"]:
            print(f"\n📊 Résumé : données insérées pour {result['location']}")
        else:
            print(f"\n⚠️ Aucune donnée insérée ({result.get('error')})")
    except KeyboardInterrupt:
        print("\n🛑 Interruption utilisateur.")
        sys.exit(130)
    except Exception as e:
        print(f"💥 Erreur critique : {e}")
        sys.exit(1)
