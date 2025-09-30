import os
import requests
import mysql.connector
from dotenv import load_dotenv
from datetime import datetime, timezone

# Charger les variables d’environnement
load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")
LAT = os.getenv("LAT")
LON = os.getenv("LON")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "inpulse_app")
DB_PASS = os.getenv("DB_PASS", "")
DB_NAME = os.getenv("DB_NAME", "inpulse")

if not API_KEY or not LAT or not LON:
    raise ValueError("❌ Vérifie que OPENWEATHER_API_KEY, LAT et LON sont bien définis dans .env")

# URL One Call API 3.0 (prévisions quotidiennes)
URL = "https://api.openweathermap.org/data/3.0/onecall"
params = {
    "lat": LAT,
    "lon": LON,
    "appid": API_KEY,
    "units": "metric",
    "exclude": "minutely,hourly,alerts"
}

print("🌦️ Récupération des données météo (One Call 3.0)...")
r = requests.get(URL, params=params)
if r.status_code != 200:
    raise ValueError(f"❌ Erreur API ({r.status_code}) : {r.text}")

data = r.json()
if "daily" not in data:
    raise ValueError("❌ Pas de données 'daily' dans la réponse API")

# Connexion MySQL
conn = mysql.connector.connect(
    host=DB_HOST,
    user=DB_USER,
    password=DB_PASS,
    database=DB_NAME
)
cursor = conn.cursor()

sql = """
INSERT INTO weather_fact (date, temperature, precipitation, humidity, wind_speed, weather_desc)
VALUES (%s, %s, %s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
    temperature=VALUES(temperature),
    precipitation=VALUES(precipitation),
    humidity=VALUES(humidity),
    wind_speed=VALUES(wind_speed),
    weather_desc=VALUES(weather_desc);
"""

# Parser et insérer
for day in data["daily"]:
    date = datetime.fromtimestamp(day["dt"], tz=timezone.utc).date()
    temp = day["temp"]["day"]
    humidity = day["humidity"]
    rain = day.get("rain", 0.0)
    wind = day["wind_speed"]
    desc = day["weather"][0]["description"].capitalize()

    cursor.execute(sql, (date, temp, rain, humidity, wind, desc))

conn.commit()
cursor.close()
conn.close()

print("✅ Données météo insérées dans weather_fact")
