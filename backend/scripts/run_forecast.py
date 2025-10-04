import sys, os
from dotenv import load_dotenv
from datetime import datetime, date

# S'assurer que backend/ est dans le PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from services.forecasting import forecast_sales
from db import SessionLocal
from models import SalesForecast  # modèle SQLAlchemy


# Charger les variables d'environnement
load_dotenv()


def run():
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] 🚀 Lancement du cron job forecast...")

    db = SessionLocal()
    try:
        forecasts = forecast_sales()  # attendu : liste de dicts [{date:..., predicted_sales:...}, ...]

        if not forecasts:
            print(f"[{timestamp}] ⚠️ Aucune prévision générée.")
            return

        inserted = 0
        for f in forecasts:
            # Validation minimale
            if "date" not in f or "predicted_sales" not in f:
                print(f"[{timestamp}] ⚠️ Prévision invalide ignorée : {f}")
                continue

            # Conversion de la date
            forecast_date = f["date"]
            if isinstance(forecast_date, str):
                try:
                    forecast_date = datetime.fromisoformat(forecast_date).date()
                except ValueError:
                    print(f"[{timestamp}] ⚠️ Date invalide ignorée : {forecast_date}")
                    continue
            elif isinstance(forecast_date, datetime):
                forecast_date = forecast_date.date()
            elif not isinstance(forecast_date, date):
                print(f"[{timestamp}] ⚠️ Format de date non reconnu : {forecast_date}")
                continue

            # Conversion du nombre prédit
            try:
                predicted_sales = float(f["predicted_sales"])
            except (ValueError, TypeError):
                print(f"[{timestamp}] ⚠️ Valeur de predicted_sales invalide : {f['predicted_sales']}")
                continue

            record = SalesForecast(
                date=forecast_date,
                predicted_sales=predicted_sales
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
