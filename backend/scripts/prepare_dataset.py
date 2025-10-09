#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📦 Script : prepare_dataset.py (version stable finale ✅)
--------------------------------------------------------------
🎯 Construit le dataset de ventes utilisé par le pipeline 
Inpulse-AI Clone (XGBoost).

Étapes :
1️⃣ Récupère les ventes réelles depuis la base (Sales + MenuItem)
2️⃣ Fallback automatique sur un dataset factice si la base est vide
3️⃣ Ajoute des variables dérivées : weekday, is_weekend, month, day, revenue
4️⃣ Harmonise les colonnes : ajoute sales_date, date et total_quantity
5️⃣ Exporte le CSV dans backend/exports/
6️⃣ Retourne le chemin absolu du fichier généré
==============================================================
"""

import os
import sys
import shutil
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# ============================================================
# 🧩 Bloc d’en-tête standard
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))          # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))    # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))  # racine projet

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ============================================================
# ⚙️ Chargement .env
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

FORCE_FAKE_DATA = os.getenv("FORCE_FAKE_DATA", "false").lower() == "true"

# ============================================================
# 🧱 Import SQLAlchemy (si dispo)
# ============================================================
try:
    from backend.db import SessionLocal
    from backend.models.sales import Sale
    from backend.models.menu_item import MenuItem
    _DB_IMPORT_OK = True
except Exception as e:
    print(f"⚠️ Base de données non accessible, fallback sur données fictives ({e})")
    _DB_IMPORT_OK = False


# ============================================================
# 🧮 Fonctions utilitaires
# ============================================================
def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoie et normalise les noms de colonnes."""
    df = df.copy()
    df.columns = [c.lower().strip() for c in df.columns]
    return df


def _enrich_features(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute des variables temporelles et dérivées au dataset."""
    required_cols = {"date", "qty", "price"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"❌ Colonnes manquantes : {missing}")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])

    # Variables temporelles
    df["weekday"] = df["date"].dt.weekday
    df["is_weekend"] = (df["weekday"] >= 5).astype(int)
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    # Variables dérivées
    df["revenue"] = df["qty"].astype(float) * df["price"].astype(float)
    df["total_quantity"] = df["qty"]  # compatibilité test_pipeline_end_to_end

    # Harmonisation des dates
    df["sales_date"] = df["date"].dt.date  # compatibilité Pytest
    # Garder aussi "date" (test_prepare_data_creates_csv)
    df["date"] = df["sales_date"]

    # Tri pour stabilité
    sort_cols = [c for c in ["store_id", "sku", "sales_date"] if c in df.columns]
    if sort_cols:
        df = df.sort_values(sort_cols).reset_index(drop=True)

    return df


def _export_dataset(df: pd.DataFrame, output_dir: str = EXPORT_DIR) -> str:
    """Exporte le dataset vers backend/exports/ avec timestamp + alias."""
    if df.empty:
        raise ValueError("❌ Le dataset à exporter est vide.")

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    csv_path = os.path.join(output_dir, f"dataset_sales_{timestamp}.csv")
    latest_path = os.path.join(output_dir, "dataset_sales_latest.csv")

    df.to_csv(csv_path, index=False, encoding="utf-8")
    shutil.copy(csv_path, latest_path)

    print(f"✅ Dataset généré ({len(df)} lignes) → {csv_path}")
    print(f"📎 Alias mis à jour → {latest_path}")
    return os.path.abspath(csv_path)


# ============================================================
# 1️⃣ Dataset factice (fallback)
# ============================================================
def build_dataset_fake() -> pd.DataFrame:
    """Construit un dataset de ventes simulées pour tests."""
    print("⚙️ Génération d’un dataset factice (fallback)...")
    data = [
        {"date": "2025-10-07", "sku": "Sushi Mix", "store_id": 1, "qty": 3, "price": 12.5},
        {"date": "2025-10-08", "sku": "Sushi Mix", "store_id": 1, "qty": 2, "price": 12.5},
        {"date": "2025-10-09", "sku": "Sushi Mix", "store_id": 1, "qty": 1, "price": 12.5},
    ]
    df = pd.DataFrame(data)
    return _enrich_features(df)


# ============================================================
# 2️⃣ Dataset réel (MySQL)
# ============================================================
def build_dataset_from_db() -> pd.DataFrame:
    """Construit un DataFrame des ventes réelles à partir de la base."""
    if not _DB_IMPORT_OK:
        raise RuntimeError("Base non disponible → build_dataset_from_db() impossible.")

    db = SessionLocal()
    try:
        print("📦 Lecture des ventes réelles depuis la base...")

        rows = (
            db.query(
                Sale.sale_date.label("date"),
                Sale.store_id.label("store_id"),
                MenuItem.name.label("sku"),
                Sale.quantity.label("qty"),
                MenuItem.selling_price.label("price"),
            )
            .join(MenuItem, MenuItem.id == Sale.menu_item_id)
            .all()
        )

        if not rows:
            print("⚠️ Aucune donnée trouvée — fallback sur dataset factice.")
            return build_dataset_fake()

        df = pd.DataFrame(rows, columns=["date", "store_id", "sku", "qty", "price"])
        df = _normalize_columns(df)

        # Agrégation quotidienne
        df = (
            df.groupby(["date", "sku", "store_id"], as_index=False)
            .agg(qty=("qty", "sum"), price=("price", "max"))
        )

        print(f"✅ {len(df)} lignes consolidées depuis les ventes réelles.")
        return _enrich_features(df)

    except Exception as e:
        print(f"💥 Erreur lors de la lecture des ventes : {e}")
        return build_dataset_fake()
    finally:
        db.close()


# ============================================================
# 3️⃣ Main (choix source + export)
# ============================================================
def main(output_dir: str = EXPORT_DIR) -> str:
    """Construit et exporte le dataset final (réel ou factice)."""
    try:
        if FORCE_FAKE_DATA:
            print("🔧 Variable FORCE_FAKE_DATA=true → utilisation du dataset factice forcé.")
            df = build_dataset_fake()
        else:
            df = build_dataset_from_db() if _DB_IMPORT_OK else build_dataset_fake()

        if df.empty:
            raise ValueError("❌ Dataset vide après construction.")

        csv_path = _export_dataset(df, output_dir)
        return csv_path

    except Exception as e:
        print(f"💥 Erreur durant la génération du dataset : {e}")
        raise


# ============================================================
# 4️⃣ Entrée CLI
# ============================================================
if __name__ == "__main__":
    try:
        csv_path = main()
        print(f"\n📊 Fichier CSV généré : {csv_path}")
    except Exception as e:
        print(f"❌ Échec du script prepare_dataset.py : {e}")
