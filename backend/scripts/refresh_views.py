# backend/scripts/refresh_views.py
"""
Script pour régénérer toutes les vues SQL nécessaires au dashboard
Inpulse-AI Clone. À exécuter manuellement ou via un cron/pipeline.

⚠️ Attention : ce script écrase les vues existantes avec CREATE OR REPLACE.
"""

import os
import re
from sqlalchemy import text, create_engine
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

# Charger .env
load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://inpulse_app:SuperMotDePasse123!@localhost:3306/inpulse"
)
engine = create_engine(DATABASE_URL, echo=False, future=True)

# =============================
# SQL des vues Dashboard
# =============================
SQL_VIEWS = """
-- Vue globale par produit
CREATE OR REPLACE VIEW dashboard_global AS
WITH recipe_costs AS (
    SELECT 
        r.id AS recipe_id,
        SUM(ri.quantity * i.cost) AS total_cost
    FROM recipes r
    JOIN recipe_ingredients ri ON r.id = ri.recipe_id
    JOIN ingredients i ON ri.ingredient_id = i.id
    GROUP BY r.id
)
SELECT 
    m.id AS menu_item_id,
    m.name AS product_name,
    SUM(oi.total_price) AS real_revenue,
    COALESCE(rc.total_cost, 0) AS recipe_cost,
    SUM(oi.total_price) - COALESCE(rc.total_cost, 0) AS gross_margin
FROM menu_items m
JOIN order_items oi ON oi.menu_item_id = m.id
LEFT JOIN recipes r ON m.recipe_id = r.id
LEFT JOIN recipe_costs rc ON r.id = rc.recipe_id
GROUP BY m.id, m.name, rc.total_cost;

-- Vue Totaux globaux
CREATE OR REPLACE VIEW dashboard_totals AS
SELECT 
    SUM(real_revenue) AS total_sales,
    SUM(gross_margin) AS total_margin,
    ROUND(SUM(gross_margin)/NULLIF(SUM(real_revenue),0)*100,2) AS margin_rate
FROM dashboard_global;

-- Top 5 Produits (CA + marge)
CREATE OR REPLACE VIEW dashboard_products_top5 AS
WITH product_stats AS (
    SELECT 
        m.id AS menu_item_id,
        m.name AS product_name,
        SUM(oi.total_price) AS total_revenue,
        COALESCE(SUM(oi.total_price),0) - COALESCE(SUM(ri.quantity * i.cost),0) AS gross_margin
    FROM menu_items m
    JOIN order_items oi ON oi.menu_item_id = m.id
    LEFT JOIN recipes r ON m.recipe_id = r.id
    LEFT JOIN recipe_ingredients ri ON ri.recipe_id = r.id
    LEFT JOIN ingredients i ON ri.ingredient_id = i.id
    GROUP BY m.id, m.name
)
SELECT * FROM (
    SELECT 'TOP_CA' AS ranking_type, product_name, total_revenue, gross_margin
    FROM product_stats
    ORDER BY total_revenue DESC
    LIMIT 5
) t1
UNION ALL
SELECT * FROM (
    SELECT 'TOP_MARGIN' AS ranking_type, product_name, total_revenue, gross_margin
    FROM product_stats
    ORDER BY gross_margin DESC
    LIMIT 5
) t2;

-- Top 5 Fournisseurs (achats + commandes)
CREATE OR REPLACE VIEW dashboard_suppliers_top5 AS
WITH supplier_stats AS (
    SELECT 
        s.id AS supplier_id,
        s.name AS supplier_name,
        COALESCE(SUM(p.amount),0) AS total_purchases,
        COALESCE(SUM(so.total_amount),0) AS total_orders,
        COALESCE(SUM(p.amount),0) + COALESCE(SUM(so.total_amount),0) AS total_spent
    FROM suppliers s
    LEFT JOIN purchases p ON p.supplier_id = s.id
    LEFT JOIN supplier_orders so ON so.supplier_id = s.id
    GROUP BY s.id, s.name
)
SELECT * FROM (
    SELECT 'TOP_SPENT' AS ranking_type, supplier_name, total_purchases, total_orders, total_spent
    FROM supplier_stats ORDER BY total_spent DESC LIMIT 5
) t1
UNION ALL
SELECT * FROM (
    SELECT 'TOP_PURCHASES' AS ranking_type, supplier_name, total_purchases, total_orders, total_spent
    FROM supplier_stats ORDER BY total_purchases DESC LIMIT 5
) t2
UNION ALL
SELECT * FROM (
    SELECT 'TOP_ORDERS' AS ranking_type, supplier_name, total_purchases, total_orders, total_spent
    FROM supplier_stats ORDER BY total_orders DESC LIMIT 5
) t3;
"""

def refresh_views():
    print("🚀 Rafraîchissement des vues dashboard...")
    statements = [
        s.strip() for s in SQL_VIEWS.split(";")
        if s.strip() and not s.strip().startswith("--")
    ]

    with engine.begin() as conn:
        for stmt in statements:
            try:
                conn.execute(text(stmt))
                # Détection du nom de la vue avec regex
                match = re.search(r"VIEW\s+([a-zA-Z0-9_]+)", stmt, re.IGNORECASE)
                view_name = match.group(1) if match else stmt[:40]
                print(f"✅ Vue recréée : {view_name}")
            except SQLAlchemyError as e:
                print(f"❌ Erreur SQL lors de l'exécution : {e}")
                print(f"👉 SQL échoué : {stmt[:120]}...")

    print("🎉 Toutes les vues ont été mises à jour avec succès.")

if __name__ == "__main__":
    refresh_views()
