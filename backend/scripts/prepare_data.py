#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📊 Script : prepare_data.py (VERSION FINALE STABLE)
--------------------------------------------------------------
Étape 1 du pipeline Inpulse-AI Clone :
- Lecture de la vue SQL `sales_aggregates`
- Ajout de variables temporelles et logiques (features)
- Export d’un dataset CSV pour le modèle XGBoost

⚙️ Sortie :
    backend/exports/dataset_sales_YYYY-MM-DD.csv
    backend/exports/dataset_sales_latest.csv (alias)
==============================================================
"""

from __future__ import annotations

import os
import sys
import pandas as pd
from datetime import datetime
from sqlalchemy import text, create_engine
from dotenv import load_dotenv

# ============================================================
# 📁 Répertoires & imports
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

# ============================================================
# ⚙️ Chargement de l’environnement
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 🔗 Connexion base de données
# ============================================================
DB_USER = os.getenv("DB_USER", "inpulse")
DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
)

try:
    from backend.db import SessionLocal
except Exception as e:
    print(f"⚠️ Import backend.db échoué ({e}), fallback sur create_engine direct.")
    SessionLocal = None  # type: ignore

# ============================================================
# 🧩 Helpers
# ============================================================
def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Renomme et nettoie les colonnes selon les conventions standardisées."""
    df = df.copy()
    df.columns = [c.lower().strip() for c in df.columns]

    rename_map = {}
    # Date
    if "date" not in df.columns:
        if "sales_date" in df.columns:
            rename_map["sales_date"] = "date"
        elif "sale_date" in df.columns:
            rename_map["sale_date"] = "date"

    # SKU
    if "sku" not in df.columns and "menu_item_name" in df.columns:
        rename_map["menu_item_name"] = "sku"

    # Quantité
    if "qty" not in df.columns:
        if "quantity" in df.columns:
            rename_map["quantity"] = "qty"
        elif "total_qty" in df.columns:
            rename_map["total_qty"] = "qty"

    # Prix
    if "price" not in df.columns:
        if "selling_price" in df.columns:
            rename_map["selling_price"] = "price"
        elif "unit_price" in df.columns:
            rename_map["unit_price"] = "price"
        elif "total_revenue" in df.columns:
            rename_map["total_revenue"] = "price"

    if rename_map:
        df.rename(columns=rename_map, inplace=True)

    return df


# ============================================================
# 🚀 Fonction principale
# ============================================================
def prepare_data() -> str:
    """
    Prépare les données de ventes depuis `sales_aggregates`
    et ajoute les features temporelles nécessaires au modèle.
    Retourne le chemin complet du CSV généré.
    """
    print("🔄 Étape 1 — Préparation des données à partir de la vue `sales_aggregates`...")

    # --- Connexion SQL ---
    engine = None
    db = None
    try:
        if SessionLocal:
            db = SessionLocal()
            engine = db.bind
        else:
            raise RuntimeError("SessionLocal non disponible")
    except Exception as e:
        print(f"⚠️ Problème avec SessionLocal → fallback sur create_engine() : {e}")
        engine = create_engine(DATABASE_URL, echo=False, future=True)

    # --- Extraction SQL ---
    try:
        query = text("SELECT * FROM sales_aggregates")
        df = pd.read_sql(query, engine)

        if df.empty:
            raise ValueError("⚠️ Aucune donnée trouvée dans la vue `sales_aggregates`.")

        print(f"📊 {len(df)} lignes chargées depuis la base MySQL.")
        df = _normalize_columns(df)

        # --- Colonnes minimales ---
        required_cols = {"date", "sku", "qty", "price"}
        missing = required_cols - set(df.columns)
        if missing:
            print(f"⚠️ Colonnes manquantes détectées : {missing} — remplissage par défaut.")
            for col in missing:
                if col == "date":
                    df[col] = pd.Timestamp(datetime.now().date())
                elif col in {"qty", "price"}:
                    df[col] = 0.0
                else:
                    df[col] = "unknown"

        # --- Nettoyage ---
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date"])
        df["qty"] = pd.to_numeric(df["qty"], errors="coerce").fillna(0)
        df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0)

        # --- Ajout des features temporelles ---
        df["year"] = df["date"].dt.year
        df["month"] = df["date"].dt.month
        df["week"] = df["date"].dt.isocalendar().week.astype(int)
        df["day_of_week"] = df["date"].dt.weekday
        df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

        # --- Colonnes finales ordonnées ---
        cols_order = [
            "date", "sku", "store_id", "qty", "price",
            "year", "month", "week", "day_of_week", "is_weekend"
        ]
        for col in cols_order:
            if col not in df.columns:
                df[col] = 0 if col != "sku" else "unknown"

        df = df[cols_order]

        # --- Export CSV ---
        today = datetime.now().strftime("%Y-%m-%d")
        export_path = os.path.join(EXPORT_DIR, f"dataset_sales_{today}.csv")
        alias_path = os.path.join(EXPORT_DIR, "dataset_sales_latest.csv")

        df.to_csv(export_path, index=False, encoding="utf-8")
        df.to_csv(alias_path, index=False, encoding="utf-8")

        print(f"✅ Dataset prêt pour le modèle : {export_path}")
        print(f"📎 Alias mis à jour → {alias_path}")
        print(f"🧩 Variables disponibles : {list(df.columns)}")

        return export_path

    except Exception as e:
        print(f"💥 Erreur pendant la préparation des données : {e}")
        raise
    finally:
        if db:
            db.close()


# ============================================================
# 🧪 Entrée CLI
# ============================================================
if __name__ == "__main__":
    try:
        csv_path = prepare_data()
        print(f"\n📂 Export terminé avec succès : {csv_path}")
    except Exception as e:
        print(f"❌ Échec du script prepare_data.py : {e}")
        sys.exit(1)
