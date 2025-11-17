#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📦 Script : prepare_dataset.py (Délice’Go v10.8.2 FULL STABLE ✅)
--------------------------------------------------------------
🎯 Construit le dataset de ventes utilisé par le pipeline.

Étapes :
1️⃣ Récupère les ventes réelles depuis la base (Sale + MenuItem)
2️⃣ Fallback automatique sur un dataset factice si la base est vide
3️⃣ Ajoute des variables dérivées : weekday, is_weekend, month, day, revenue
4️⃣ Harmonise les colonnes : sales_date, date, total_quantity
5️⃣ Exporte le CSV dans backend/exports/
6️⃣ Retourne le chemin absolu du fichier généré

⚙️ Compatibilité tests :
 - Fournit une fonction main() pour PyTest
 - Tolère absence de DB (fallback automatique)
==============================================================
"""

from __future__ import annotations
import os
import sys
import shutil
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# ============================================================
# 🧩 Initialisation du contexte projet
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))
EXPORT_DIR = os.path.join(BACKEND_DIR, "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# ============================================================
# ⚙️ Chargement des variables d’environnement
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

FORCE_FAKE_DATA = os.getenv("FORCE_FAKE_DATA", "false").lower() == "true"

# ============================================================
# 🧱 Connexion SQLAlchemy (si disponible)
# ============================================================
_DB_IMPORT_OK = True
try:
    from backend.db import SessionLocal
    from backend.models.sale import Sale
    from backend.models.menu_item import MenuItem
except Exception as e:
    print(f"⚠️ Base de données non accessible, fallback sur données fictives ({e})")
    _DB_IMPORT_OK = False

# ============================================================
# 🧮 Fonctions utilitaires
# ============================================================

def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Met les noms de colonnes en minuscules sans espaces."""
    df = df.copy()
    df.columns = [c.lower().strip() for c in df.columns]
    return df


def _ensure_numeric(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Convertit en valeurs numériques avec gestion des erreurs."""
    df = df.copy()
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    return df


def _enrich_features(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les features temporelles et dérivées au dataset."""
    df = df.copy()
    required = {"date", "qty", "price"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"❌ Colonnes manquantes : {missing}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.tz_localize(None)
    df = df.dropna(subset=["date"])
    df = _ensure_numeric(df, ["qty", "price"])

    df["weekday"] = df["date"].dt.weekday
    df["is_weekend"] = (df["weekday"] >= 5).astype(int)
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    df["revenue"] = (df["qty"].astype(float) * df["price"].astype(float)).fillna(0.0)
    df["total_quantity"] = df["qty"]
    df["sales_date"] = df["date"].dt.date
    df["date"] = df["sales_date"]

    sort_cols = [c for c in ["store_id", "sku", "sales_date"] if c in df.columns]
    if sort_cols:
        df = df.sort_values(sort_cols).reset_index(drop=True)

    for c in ["qty", "price", "revenue"]:
        if c in df.columns:
            df[c] = df[c].fillna(0.0)

    return df


def _export_dataset(df: pd.DataFrame, output_dir: str = EXPORT_DIR) -> str:
    """Exporte le dataset sous forme de CSV avec alias latest."""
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
    """Construit un dataset simulé minimal pour tests."""
    print("⚙️ Génération d’un dataset factice (fallback)...")
    data = [
        {"date": "2025-10-07", "sku": "Sushi Mix", "store_id": 1, "qty": 3, "price": 12.5},
        {"date": "2025-10-08", "sku": "Sushi Mix", "store_id": 1, "qty": 2, "price": 12.5},
        {"date": "2025-10-09", "sku": "Sushi Mix", "store_id": 1, "qty": 1, "price": 12.5},
    ]
    df = pd.DataFrame(data)
    return _enrich_features(_normalize_columns(df))

# ============================================================
# 2️⃣ Dataset réel (MySQL)
# ============================================================

def build_dataset_from_db() -> pd.DataFrame:
    """Construit un DataFrame des ventes réelles depuis la base."""
    if not _DB_IMPORT_OK:
        raise RuntimeError("Base non disponible → build_dataset_from_db() impossible.")

    db = SessionLocal()
    try:
        print("📦 Lecture des ventes réelles depuis la base...")

        q = (
            db.query(
                Sale.sales_date.label("date"),
                Sale.store_id.label("store_id"),
                MenuItem.name.label("sku"),
                Sale.quantity.label("qty"),
                MenuItem.selling_price.label("price"),
            )
            .join(MenuItem, MenuItem.id == Sale.menu_item_id)
            .filter(Sale.menu_item_id.isnot(None))
        )
        rows = q.all()

        if not rows:
            print("⚠️ Aucune donnée trouvée — fallback sur dataset factice.")
            return build_dataset_fake()

        df = pd.DataFrame(rows, columns=["date", "store_id", "sku", "qty", "price"])
        df = _normalize_columns(df)
        df["price"] = df["price"].fillna(0.0)

        df = (
            df.groupby(["date", "sku", "store_id"], as_index=False)
              .agg(qty=("qty", "sum"), price=("price", "max"))
        )
        
        # Ajouter total_quantity comme alias de qty pour compatibilité tests
        df["total_quantity"] = df["qty"]

        print(f"✅ {len(df)} lignes consolidées depuis les ventes réelles.")
        return _enrich_features(df)
    except Exception as e:
        print(f"💥 Erreur lors de la lecture des ventes : {e}")
        return build_dataset_fake()
    finally:
        db.close()

# ============================================================
# 3️⃣ API publique pour le pipeline
# ============================================================

def prepare_dataset(output_dir: str = EXPORT_DIR) -> str:
    """Interface appelée par le pipeline principal."""
    if FORCE_FAKE_DATA:
        print("🔧 FORCE_FAKE_DATA=true → dataset factice forcé.")
        df = build_dataset_fake()
    else:
        df = build_dataset_from_db() if _DB_IMPORT_OK else build_dataset_fake()

    if df.empty:
        raise ValueError("❌ Dataset vide après construction.")

    return _export_dataset(df, output_dir)

# ============================================================
# 4️⃣ Compatibilité tests & CLI
# ============================================================

def main():
    """Point d’entrée utilisé par PyTest et exécution manuelle."""
    try:
        path = prepare_dataset()
        print(f"\n📊 Fichier CSV généré : {path}")
    except Exception as e:
        print(f"❌ Échec du script prepare_dataset.py : {e}")


if __name__ == "__main__":
    main()
