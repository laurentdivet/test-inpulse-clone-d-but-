#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Inpulse-AI Clone — Génération dataset ventes (prévision)
------------------------------------------------------------
Construit un CSV exploitable pour `prepare_dataset.py` :
- Basé sur les ventes réelles (table sales)
- Inclut menu_items, stores et features temporelles
============================================================
"""

import os
import socket
import pandas as pd
from sqlalchemy import text, create_engine
from dotenv import load_dotenv
from datetime import datetime

# ==========================================================
# ⚙️ Détection Docker / Local
# ==========================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
dotenv_path = os.path.join(ROOT_DIR, ".env")
if os.path.exists(dotenv_path):
    load_dotenv(dotenv_path)

def detect_env() -> str:
    if os.path.exists("/.dockerenv"):
        return "docker"
    if "inpulse" in socket.gethostname().lower():
        return "docker"
    return "local"

context = detect_env()
curr_host = os.getenv("DB_HOST")
if context == "local" and curr_host == "db":
    os.environ["DB_HOST"] = "127.0.0.1"
    print("💡 Mode local détecté — DB_HOST -> 127.0.0.1")
elif context == "docker" and curr_host != "db":
    os.environ["DB_HOST"] = "db"
    print("🐳 Mode Docker détecté — DB_HOST -> db")

# ==========================================================
# 🔗 Connexion SQLAlchemy
# ==========================================================
from urllib.parse import quote_plus

DB_USER = os.getenv("DB_USER", "inpulse")
DB_PASSWORD = quote_plus(os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!"))
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL, future=True)

print(f"✅ Connexion établie à : {DATABASE_URL.replace(DB_PASSWORD, '***')}")

# ==========================================================
# 🧠 Extraction + Features
# ==========================================================
def generate_sales_dataset(output_dir="backend/exports"):
    sql = text("""
        SELECT
            s.id AS sale_id,
            s.sale_date,
            s.store_id,
            st.name AS store_name,
            s.menu_item_id,
            mi.name AS menu_item_name,
            mi.category,
            mi.selling_price,
            s.quantity,
            s.revenue,
            s.gross_margin
        FROM sales s
        LEFT JOIN menu_items mi ON s.menu_item_id = mi.id
        LEFT JOIN stores st ON s.store_id = st.id
        ORDER BY s.sale_date ASC;
    """)
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)

    if df.empty:
        print("⚠️ Aucune vente trouvée en base. Lance d’abord `seed_sales_history.py`.")
        return None

    # === Ajout des features temporelles ===
    df["sale_date"] = pd.to_datetime(df["sale_date"])
    df["weekday"] = df["sale_date"].dt.weekday
    df["is_weekend"] = df["weekday"].isin([5, 6]).astype(int)
    df["month"] = df["sale_date"].dt.month
    df["day"] = df["sale_date"].dt.day

    # === Nettoyage ===
    df = df.dropna(subset=["menu_item_name", "store_name"])

    # === Export ===
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    csv_path = os.path.join(output_dir, f"dataset_sales_{timestamp}.csv")
    alias_path = os.path.join(output_dir, "dataset_sales_latest.csv")

    df.to_csv(csv_path, index=False)
    df.to_csv(alias_path, index=False)

    print(f"✅ Dataset généré : {csv_path}")
    print(f"📎 Alias mis à jour : {alias_path}")
    print(f"🧮 {len(df)} lignes exportées, {df['store_name'].nunique()} stores, {df['menu_item_name'].nunique()} produits.")
    print("\n🔍 Aperçu :")
    print(df.head().to_string(index=False))

    return csv_path

# ==========================================================
# 🚀 Main
# ==========================================================
if __name__ == "__main__":
    try:
        path = generate_sales_dataset()
        if path:
            print("\n🎉 Export dataset terminé avec succès !")
    except Exception as e:
        print(f"❌ Erreur critique durant la génération du dataset : {e}")
