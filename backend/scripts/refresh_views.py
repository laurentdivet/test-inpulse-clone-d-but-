#!/usr/bin/env python3
"""
==========================================================
 Script : backend/scripts/refresh_views.py
----------------------------------------------------------
Régénère toutes les vues SQL du dashboard Inpulse-AI Clone.

- Utilisé dans le pipeline (run_pipeline.py)
- Peut être exécuté manuellement ou via cron
- Ecrase les vues existantes via CREATE OR REPLACE VIEW

💡 Les vues générées alimentent les dashboards :
    - Produits top 5
    - Fournisseurs top 5
    - Clients top 5
    - Totaux et prévisions
==========================================================
"""

import os
import re
import sys
import textwrap
from sqlalchemy import text, create_engine
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

# ==========================================================
# Initialisation du contexte et variables d'environnement
# ==========================================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

load_dotenv()

# --- Récupération de la connexion ---
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "inpulse")
    DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# --- Fallback SQLite pour tests offline ---
if not DATABASE_URL or "mysql" not in DATABASE_URL:
    DATABASE_URL = "sqlite+pysqlite:///:memory:"

# ==========================================================
# Création du moteur SQLAlchemy
# ==========================================================
try:
    engine = create_engine(DATABASE_URL, echo=False, future=True)
except Exception as e:
    print(f"❌ Erreur : impossible de créer le moteur SQLAlchemy → {e}")
    sys.exit(1)


# ==========================================================
# Définition des vues SQL du dashboard
# ==========================================================
SQL_VIEWS = textwrap.dedent("""
    -- ==============================================
    -- Vue 1 : Totaux globaux (CA, commandes, clients)
    -- ==============================================
    CREATE OR REPLACE VIEW dashboard_totals AS
    SELECT 
        SUM(o.total_amount) AS total_sales,
        COUNT(o.id) AS total_orders,
        COUNT(DISTINCT o.customer_id) AS total_customers
    FROM orders o;

    -- ==============================================
    -- Vue 2 : Top 5 produits par chiffre d'affaires
    -- ==============================================
    CREATE OR REPLACE VIEW dashboard_products_top5 AS
    SELECT 
        m.id AS menu_item_id,
        m.name AS product_name,
        ROUND(SUM(oi.total_price), 2) AS total_revenue,
        COUNT(oi.id) AS total_items_sold
    FROM menu_items m
    JOIN order_items oi ON oi.menu_item_id = m.id
    GROUP BY m.id, m.name
    ORDER BY total_revenue DESC
    LIMIT 5;

    -- ==============================================
    -- Vue 3 : Top 5 fournisseurs par dépenses totales
    -- ==============================================
    CREATE OR REPLACE VIEW dashboard_suppliers_top5 AS
    SELECT 
        s.id AS supplier_id,
        s.name AS supplier_name,
        ROUND(SUM(p.total_amount), 2) AS total_spent,
        COUNT(p.id) AS total_purchases
    FROM suppliers s
    LEFT JOIN purchases p ON p.supplier_id = s.id
    GROUP BY s.id, s.name
    ORDER BY total_spent DESC
    LIMIT 5;

    -- ==============================================
    -- Vue 4 : Top 5 clients par chiffre d'affaires
    -- ==============================================
    CREATE OR REPLACE VIEW dashboard_customers_top5 AS
    SELECT 
        c.id AS customer_id,
        c.name AS customer_name,
        ROUND(SUM(o.total_amount), 2) AS total_spent,
        COUNT(o.id) AS total_orders
    FROM customers c
    LEFT JOIN orders o ON o.customer_id = c.id
    GROUP BY c.id, c.name
    ORDER BY total_spent DESC
    LIMIT 5;

    -- ==============================================
    -- Vue 5 : Détail des prévisions de ventes
    -- ==============================================
    CREATE OR REPLACE VIEW dashboard_forecasts AS
    SELECT 
        f.id AS forecast_id,
        f.date,
        f.menu_item_id,
        m.name AS product_name,
        ROUND(f.predicted_sales, 2) AS predicted_sales,
        f.model_version,
        f.horizon AS forecast_horizon
    FROM sales_forecasts f
    LEFT JOIN menu_items m ON f.menu_item_id = m.id
    ORDER BY f.date DESC, m.name ASC;
""")


# ==========================================================
# Fonction principale
# ==========================================================
def refresh_views():
    """Rafraîchit toutes les vues SQL du dashboard."""
    print("🚀 Rafraîchissement des vues SQL du dashboard...\n")

    # Découpe les statements SQL
    statements = [
        stmt.strip()
        for stmt in SQL_VIEWS.split(";")
        if stmt.strip() and not stmt.strip().startswith("--")
    ]

    total = len(statements)
    success = 0

    with engine.begin() as conn:
        for stmt in statements:
            try:
                conn.execute(text(stmt))
                match = re.search(r"VIEW\\s+([a-zA-Z0-9_]+)", stmt, re.IGNORECASE)
                view_name = match.group(1) if match else "vue_inconnue"
                print(f"✅ Vue recréée : {view_name}")
                success += 1
            except SQLAlchemyError as e:
                print(f"❌ Erreur SQL ({view_name}) : {e}\n")

    print(f"\n🎯 Résumé : {success}/{total} vues mises à jour avec succès.")


# ==========================================================
# Entrée principale
# ==========================================================
if __name__ == "__main__":
    try:
        refresh_views()
    except Exception as e:
        print(f"💥 Erreur inattendue : {e}")
        sys.exit(1)
