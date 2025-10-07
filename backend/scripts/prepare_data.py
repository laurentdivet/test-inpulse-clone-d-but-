#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📊 Script : prepare_data.py
--------------------------------------------------------------
Étape 1 du pipeline Inpulse-AI Clone :
- Lecture de la vue SQL `sales_aggregates`
- Ajout de variables temporelles et logiques (features)
- Export d’un dataset CSV pour le modèle XGBoost

⚙️ Sortie :
    backend/exports/dataset_sales_YYYY-MM-DD.csv
==============================================================
"""

import os
import sys
import pandas as pd
from datetime import datetime
from sqlalchemy import text, create_engine
from dotenv import load_dotenv

# ============================================================
# 🧩 Bloc d’en-tête standard (anti-doublon & imports robustes)
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if "backend" not in sys.modules:
    import backend  # noqa: F401

# ============================================================
# ⚙️ Chargement des variables d’environnement
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

DB_USER = os.getenv("DB_USER", "inpulse")
DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
)

# ============================================================
# 📦 Import SQLAlchemy local
# ============================================================
try:
    from backend.db import SessionLocal
except Exception as e:
    print(f"⚠️ Import backend.db échoué ({e}), fallback sur create_engine() direct.")

# ============================================================
# 🚀 Fonction principale
# ============================================================
def prepare_data() -> str:
    """
    Prépare les données agrégées de ventes et ajoute les features temporelles.
    Retourne le chemin complet du CSV généré.
    """
    print("🔄 Étape 1 — Préparation des données à partir de `sales_aggregates`...")

    # --- Connexion SQLAlchemy ---
    engine = None
    try:
        db = SessionLocal()
        engine = db.bind
    except Exception as e:
        print(f"⚠️ Problème avec SessionLocal → fallback sur create_engine() : {e}")
        engine = create_engine(DATABASE_URL, echo=False, future=True)

    # --- Extraction SQL ---
    try:
        query = text("SELECT * FROM sales_aggregates")
        df = pd.read_sql(query, engine)

        if df.empty:
            raise ValueError("Aucune donnée trouvée dans la vue `sales_aggregates`.")

        print(f"📊 {len(df)} lignes chargées depuis la base MySQL.")

        # --- Vérification de la colonne date ---
        if "sales_date" not in df.columns:
            raise ValueError("❌ Colonne manquante : 'sales_date'")

        # --- Nettoyage & typage ---
        df["sales_date"] = pd.to_datetime(df["sales_date"], errors="coerce")
        df = df.dropna(subset=["sales_date"])

        # --- Ajout de features temporelles ---
        df["year"] = df["sales_date"].dt.year
        df["month"] = df["sales_date"].dt.month
        df["week"] = df["sales_date"].dt.isocalendar().week.astype(int)
        df["day_of_week"] = df["sales_date"].dt.dayofweek
        df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)

        # --- Renommer pour compatibilité modèle ---
        df = df.rename(columns={"sales_date": "date", "sales_qty": "qty"})

        # --- Vérification colonnes clés ---
        required_cols = {"date", "sku", "qty", "price"}
        missing = required_cols - set(df.columns)
        if missing:
            print(f"⚠️ Colonnes manquantes dans la vue : {missing}")
            for col in missing:
                df[col] = 0.0

        # --- Export CSV ---
        today = datetime.now().strftime("%Y-%m-%d")
        export_name = f"dataset_sales_{today}.csv"
        export_path = os.path.join(EXPORT_DIR, export_name)

        df.to_csv(export_path, index=False, encoding="utf-8")
        print(f"✅ Dataset prêt pour le modèle : {export_path}")
        print(f"🧩 Variables incluses : {list(df.columns)}")
        return export_path

    except Exception as e:
        print(f"💥 Erreur pendant la préparation des données : {e}")
        raise
    finally:
        if "db" in locals():
            db.close()

# ============================================================
# 🧪 Entrée CLI
# ============================================================
if __name__ == "__main__":
    try:
        csv_path = prepare_data()
        print(f"\n📂 Export terminé : {csv_path}")
    except Exception as e:
        print(f"❌ Échec du script prepare_data.py : {e}")
