#!/usr/bin/env python3
"""
Service : Fetch Weather Data (7-Day Forecast)
---------------------------------------------
Récupère la météo actuelle + prévisions sur 7 jours (API OpenWeather OneCall)
et stocke les données dans la table `weather_data`.

Chaque jour : 1 ligne par date et par ville.
Le script est idempotent (met à jour si déjà existant).
"""

import os
import requests
from datetime import datetime, timedelta, date
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from dotenv import load_dotenv
from db import SessionLocal
from backend.models.weather_data import WeatherData

# ======================================================
# 🔧 Configuration & Environnement
# ======================================================
load_dotenv()
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Paris,FR")

if not OPENWEATHER_API_KEY:
    raise RuntimeError("❌ Clé API OpenWeather manquante dans .env (OPENWEATHER_API_KEY).")

# URL d’API
GEOCODING_URL = "https://api.openweathermap.org/geo/1.0/direct"
ONECALL_URL = "https://api.openweathermap.org/data/2.5/onecall"
UNITS = "metric"
LANG = "fr"


# ======================================================
# 🔹 Étape 1 : Géocodage de la ville
# ======================================================
def get_coordinates(city: str) -> tuple[float, float] | None:
    """Retourne (latitude, longitude) pour une ville donnée."""
    params = {"q": city, "appid": OPENWEATHER_API_KEY, "limit": 1}
    try:
        r = requests.get(GEOCODING_URL, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
        if not data:
            print(f"⚠️ Aucune coordonnée trouvée pour {city}.")
            return None
        lat, lon = data[0]["lat"], data[0]["lon"]
        print(f"📍 Coordonnées de {city} : lat={lat}, lon={lon}")
        return lat, lon
    except Exception as e:
        print(f"❌ Erreur lors du géocodage de {city} : {e}")
        return None


# ======================================================
# 🔹 Étape 2 : Récupération des prévisions 7 jours
# ======================================================
def fetch_weather_forecast(city: str = DEFAULT_CITY) -> list[dict]:
    """Récupère les prévisions météo sur 7 jours pour une ville donnée."""
    coords = get_coordinates(city)
    if not coords:
        return []

    lat, lon = coords
    params = {
        "lat": lat,
        "lon": lon,
        "appid": OPENWEATHER_API_KEY,
        "units": UNITS,
        "lang": LANG,
        "exclude": "minutely,hourly,alerts",
    }

    try:
        r = requests.get(ONECALL_URL, params=params, timeout=15)
        r.raise_for_status()
        data = r.json()

        daily_forecasts = []
        for day in data.get("daily", []):
            forecast_date = datetime.fromtimestamp(day["dt"]).date()
            daily = {
                "date": forecast_date,
                "location": city,
                "temperature": day["temp"]["day"],
                "temp_min": day["temp"]["min"],
                "temp_max": day["temp"]["max"],
                "humidity": day.get("humidity"),
                "rain_mm": day.get("rain", 0.0),
                "wind_speed": day.get("wind_speed"),
                "weather_desc": day["weather"][0]["description"].capitalize(),
            }
            daily_forecasts.append(daily)

        print(f"🌦️ {len(daily_forecasts)} jours de prévisions récupérés pour {city}.")
        return daily_forecasts

    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erreur API OpenWeather : {e}")
        return []
    except Exception as e:
        print(f"❌ Erreur inattendue (fetch_weather_forecast) : {e}")
        return []


# ======================================================
# 🔹 Étape 3 : Insertion / mise à jour en base
# ======================================================
def store_weather(data_list: list[dict]) -> None:
    """Insère ou met à jour plusieurs lignes météo dans la base."""
    if not data_list:
        print("⚠️ Aucun relevé météo à enregistrer.")
        return

    session = SessionLocal()
    inserted, updated = 0, 0

    try:
        for data in data_list:
            stmt = select(WeatherData).where(
                WeatherData.date == data["date"],
                WeatherData.location == data["location"],
            )
            existing = session.scalars(stmt).first()

            if existing:
                for key, value in data.items():
                    setattr(existing, key, value)
                updated += 1
            else:
                session.add(WeatherData(**data))
                inserted += 1

        session.commit()
        print(f"✅ Météo enregistrée : {inserted} ajout(s), {updated} mise(s) à jour.")

    except SQLAlchemyError as e:
        session.rollback()
        print(f"❌ Erreur SQLAlchemy (store_weather) : {e}")
    except Exception as e:
        session.rollback()
        print(f"⚠️ Erreur inattendue (store_weather) : {e}")
    finally:
        session.close()


# ======================================================
# 🔹 CLI — Exécution directe
# ======================================================
if __name__ == "__main__":
    print("🚀 Lancement du fetch météo (prévisions 7 jours)...")
    forecasts = fetch_weather_forecast()
    store_weather(forecasts)
    print("🌤️ Données météo actualisées avec succès.")
