import os
from dotenv import load_dotenv
from datetime import datetime

from services.forecasting import forecast_sales
from db import SessionLocal
from models import SalesForecast  # modèle créé ci-dessus

# Charger les variables d'environnement
load_dotenv()

def run():
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] 🚀 Lancement du cron job forecast...")

    db = SessionLocal()
    try:
        forecasts = forecast_sales()  # ta fonction doit retourner une liste de dicts
        inserted = 0
        for f in forecasts:
            record = SalesForecast(
                date=f["date"],
                predicted_sales=f["predicted_sales"]
            )
            db.add(record)
            inserted += 1
        db.commit()
        print(f"[{timestamp}] ✅ {inserted} prévisions insérées avec succès")
    except Exception as e:
        db.rollback()
        print(f"[{timestamp}] ❌ Erreur lors de l'insertion des prévisions : {e}")
    finally:
        db.close()

if __name__ == "__main__":
    run()
