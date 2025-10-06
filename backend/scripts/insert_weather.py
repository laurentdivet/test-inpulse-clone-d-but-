#!/usr/bin/env python3
"""
Script : insert_weather.py
--------------------------
Récupère les données météo depuis l’API OpenWeather
et les insère dans la table `weather_data`.

Utilisation :
    python backend/scripts/insert_weather.py
"""

import os
import sys
import requests
from datetime import datetime
from dotenv import load_dotenv

# === Préparer l’environnement ===
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if BACKEND_DIR not in sys.path:
    sys.path.append(BACKEND_DIR)

from db import SessionLocal
from models.weather_data import WeatherData

# === Charger les variables d’environnement ===
load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
LOCATION = os.getenv("WEATHER_LOCATION", "Paris,FR")  # valeur par défaut
UNITS = os.getenv("WEATHER_UNITS", "metric")  # °C, km/h, etc.
LANG = os.getenv("WEATHER_LANG", "fr")

if not OPENWEATHER_API_KEY:
    print("❌ Clé API OpenWeather manquante. Ajoute-la dans ton fichier .env :")
    print("   OPENWEATHER_API_KEY=ta_cle_api")
    sys.exit(1)

# === Endpoint OpenWeather ===
API_URL = "https://api.openweathermap.org/data/2.5/weather"


def fetch_weather_data(location: str):
    """Récupère les données météo pour une localisation donnée."""
    params = {
        "q": location,
        "appid": OPENWEATHER_API_KEY,
        "units": UNITS,
        "lang": LANG,
    }

    print(f"🌦️  Récupération des données météo pour {location}...")
    response = requests.get(API_URL, params=params)

    if response.status_code != 200:
        print(f"❌ Erreur API OpenWeather ({response.status_code}): {response.text}")
        return None

    data = response.json()
    weather_info = {
        "date": datetime.utcnow().date(),
        "location": location,
        "temperature": data["main"].get("temp"),
        "temp_min": data["main"].get("temp_min"),
        "temp_max": data["main"].get("temp_max"),
        "humidity": data["main"].get("humidity"),
        "rain_mm": data.get("rain", {}).get("1h", 0.0) or data.get("rain", {}).get("3h", 0.0) or 0.0,
        "wind_speed": data.get("wind", {}).get("speed", 0.0),
        "weather_desc": data["weather"][0].get("description", "").capitalize(),
    }

    print(f"✅ Données récupérées : {weather_info}")
    return weather_info


def insert_weather_to_db(weather_info: dict):
    """Insère un enregistrement météo dans la base MySQL."""
    if not weather_info:
        print("⚠️ Aucune donnée météo à insérer.")
        return

    db = SessionLocal()
    try:
        # Vérifier si les données existent déjà pour cette date + ville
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

        # Créer un nouvel enregistrement
        record = WeatherData(**weather_info)
        db.add(record)
        db.commit()
        print(f"🌤️ Données météo insérées pour {weather_info['location']} ({weather_info['date']}).")

    except Exception as e:
        db.rollback()
        print(f"❌ Erreur d’insertion en base : {e}")
    finally:
        db.close()


if __name__ == "__main__":
    weather = fetch_weather_data(LOCATION)
    insert_weather_to_db(weather)
