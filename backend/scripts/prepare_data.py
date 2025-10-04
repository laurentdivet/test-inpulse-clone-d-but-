# backend/scripts/prepare_data.py

import sys, os
import pandas as pd
from sqlalchemy import text
from dotenv import load_dotenv

# Ajouter la racine backend/ au PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from db import SessionLocal  # ✅ fonctionne maintenant


# Charger les variables d'environnement
load_dotenv()

EXPORT_DIR = os.path.join("exports")
os.makedirs(EXPORT_DIR, exist_ok=True)


def prepare_data():
    """
    Étape 1 du pipeline :
    Préparation des données pour le forecast.
    - Lecture des ventes agrégées (vue sales_aggregates)
    - Ajout de features temporelles
    - Sauvegarde en CSV
    """
    db = SessionLocal()
    try:
        print("🔄 Préparation des données...")

        # Charger la vue sales_aggregates
        query = text("SELECT * FROM sales_aggregates")
        df = pd.read_sql(query, db.bind)

        if df.empty:
            print("⚠️ Aucune donnée trouvée dans sales_aggregates.")
            return

        print(f"📊 {len(df)} lignes chargées depuis sales_aggregates.")

        # Conversion dates
        df["sales_date"] = pd.to_datetime(df["sales_date"])

        # Ajout de features temporelles
        df["year"] = df["sales_date"].dt.year
        df["month"] = df["sales_date"].dt.month
        df["week"] = df["sales_date"].dt.isocalendar().week
        df["day_of_week"] = df["sales_date"].dt.dayofweek
        df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)

        # Sauvegarde CSV (timestamp pour éviter l’écrasement)
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        export_path = os.path.join(EXPORT_DIR, f"dataset_sales_{today}.csv")

        df.to_csv(export_path, index=False)
        print(f"✅ Dataset sauvegardé : {export_path}")

    except Exception as e:
        print(f"❌ Erreur préparation données : {e}")
    finally:
        db.close()


if __name__ == "__main__":
    prepare_data()
