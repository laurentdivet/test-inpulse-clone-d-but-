#!/usr/bin/env python3
"""
Script : backend/scripts/prepare_data.py
----------------------------------------
Étape 1 du pipeline Inpulse-AI Clone :
- Lecture de la vue `sales_aggregates`
- Ajout de variables temporelles (features)
- Export d’un CSV prêt pour le modèle XGBoost
"""

import os
import sys
import pandas as pd
from datetime import datetime
from sqlalchemy import text, create_engine
from dotenv import load_dotenv

# ==========================================================
# 🧭 Préparer le chemin d’accès aux modules backend
# ==========================================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from db import SessionLocal  # ✅ import fonctionnel grâce au PYTHONPATH

# ==========================================================
# ⚙️ Chargement configuration
# ==========================================================
load_dotenv()

EXPORT_DIR = os.path.join(BASE_DIR, "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
)


# ==========================================================
# 🚀 Fonction principale
# ==========================================================
def prepare_data():
    """
    Étape 1 du pipeline :
    Prépare et exporte les données de ventes + météo en CSV.
    """
    print("🔄 Préparation des données...")

    # --- Connexion SQLAlchemy ---
    try:
        db = SessionLocal()
        engine = db.bind
    except Exception as e:
        print(f"⚠️ Erreur avec SessionLocal, fallback sur create_engine() : {e}")
        engine = create_engine(DATABASE_URL, echo=False, future=True)

    try:
        # --- Lecture de la vue sales_aggregates ---
        query = text("SELECT * FROM sales_aggregates")
        df = pd.read_sql(query, engine)

        if df.empty:
            print("⚠️ Aucune donnée trouvée dans sales_aggregates.")
            return

        print(f"📊 {len(df)} lignes chargées depuis sales_aggregates.")

        # --- Vérification de la colonne date ---
        if "sales_date" not in df.columns:
            raise ValueError("La colonne 'sales_date' est manquante dans sales_aggregates.")

        # --- Ajout de features temporelles ---
        df["sales_date"] = pd.to_datetime(df["sales_date"])
        df["year"] = df["sales_date"].dt.year
        df["month"] = df["sales_date"].dt.month
        df["week"] = df["sales_date"].dt.isocalendar().week
        df["day_of_week"] = df["sales_date"].dt.dayofweek
        df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)

        # --- Export CSV ---
        today = datetime.now().strftime("%Y-%m-%d")
        filename = f"dataset_sales_{today}.csv"
        export_path = os.path.join(EXPORT_DIR, filename)

        df.to_csv(export_path, index=False, encoding="utf-8")
        print(f"✅ Dataset sauvegardé : {export_path}")

    except Exception as e:
        print(f"❌ Erreur pendant la préparation des données : {e}")
    finally:
        if "db" in locals():
            db.close()


# ==========================================================
# 🧩 Entrée principale
# ==========================================================
if __name__ == "__main__":
    prepare_data()
