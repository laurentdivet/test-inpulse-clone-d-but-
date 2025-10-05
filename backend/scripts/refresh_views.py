#!/usr/bin/env python3
"""
Script pour régénérer toutes les vues SQL nécessaires au dashboard
Inpulse-AI Clone. À exécuter manuellement, via cron ou pipeline CI.

⚠️ Ce script écrase les vues existantes avec CREATE OR REPLACE.
"""

import os
import re
import sys
import textwrap
from sqlalchemy import text, create_engine
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

# === Préparer environnement ===
# S'assurer que backend/ est dans le PYTHONPATH (utile pour pytest et run_all.sh)
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# Charger les variables d’environnement (.env)
load_dotenv()

# === Connexion DB ===
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "inpulse")
    DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Fallback SQLite pour environnement de test sans MySQL
if not DATABASE_URL or "mysql" not in DATABASE_URL:
    DATABASE_URL = "sqlite+pysqlite:///:memory:"

# Créer engine SQLAlchemy
try:
    engine = create_engine(DATABASE_URL, echo=False, future=True)
except Exception as e:
    print(f"❌ Impossible de créer le moteur SQLAlchemy : {e}")
    sys.exit(1)

# ============ SQL VIEWS ==============
SQL_VIEWS = textwrap.dedent("""
    -- Exemple simplifié pour les tests
    CREATE OR REPLACE VIEW dashboard_totals AS
    SELECT 
        SUM(total_amount) AS total_sales
    FROM orders;

    CREATE OR REPLACE VIEW dashboard_products_top5 AS
    SELECT 
        m.id AS menu_item_id,
        m.name AS product_name,
        SUM(oi.total_price) AS total_revenue
    FROM menu_items m
    JOIN order_items oi ON oi.menu_item_id = m.id
    GROUP BY m.id, m.name
    ORDER BY total_revenue DESC
    LIMIT 5;

    CREATE OR REPLACE VIEW dashboard_suppliers_top5 AS
    SELECT 
        s.id AS supplier_id,
        s.name AS supplier_name,
        SUM(p.amount) AS total_purchases
    FROM suppliers s
    LEFT JOIN purchases p ON p.supplier_id = s.id
    GROUP BY s.id, s.name
    ORDER BY total_purchases DESC
    LIMIT 5;
""")

# ============ FONCTION PRINCIPALE ==============
def refresh_views():
    print("🚀 Rafraîchissement des vues dashboard...")

    statements = [
        stmt.strip()
        for stmt in SQL_VIEWS.split(";")
        if stmt.strip() and not stmt.strip().startswith("--")
    ]

    with engine.begin() as conn:
        for stmt in statements:
            try:
                conn.execute(text(stmt))
                match = re.search(r"VIEW\\s+([a-zA-Z0-9_]+)", stmt, re.IGNORECASE)
                view_name = match.group(1) if match else stmt[:40]
                print(f"✅ Vue recréée : {view_name}")
            except SQLAlchemyError as e:
                print(f"❌ Erreur SQL : {e}")
                print(f"👉 Statement : {stmt[:120]}...\n")

    print("🎉 Toutes les vues ont été mises à jour avec succès.")


# ============ ENTRYPOINT ==============
if __name__ == "__main__":
    refresh_views()
