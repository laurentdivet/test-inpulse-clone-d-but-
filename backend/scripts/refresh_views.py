#!/usr/bin/env python3
"""
Script pour régénérer toutes les vues SQL nécessaires au dashboard
Inpulse-AI Clone. À exécuter manuellement ou via un cron/pipeline.

⚠️ Attention : ce script écrase les vues existantes avec CREATE OR REPLACE.
"""

import os
import re
import textwrap
from sqlalchemy import text, create_engine
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

# Charger les variables d’environnement
load_dotenv()

# Connexion DB
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "inpulse")
    DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Créer engine SQLAlchemy
engine = create_engine(DATABASE_URL, echo=False, future=True)

# ============ SQL VIEWS ==============
SQL_VIEWS = textwrap.dedent("""
    -- Vue des ventes agrégées enrichies
    CREATE OR REPLACE VIEW sales_aggregates AS
    SELECT 
        DATE(o.created_at) AS sales_date,
        oi.menu_item_id,
        mi.name AS menu_item_name,
        o.id AS order_id,
        o.customer_id,
        o.total_amount AS order_total,
        SUM(oi.quantity) AS total_quantity,
        SUM(oi.total_price) AS total_revenue,
        ROUND(AVG(oi.total_price / NULLIF(oi.quantity, 0)), 2) AS avg_price
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.id
    JOIN menu_items mi ON oi.menu_item_id = mi.id
    GROUP BY DATE(o.created_at), oi.menu_item_id, mi.name, o.id, o.customer_id, o.total_amount;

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

    -- Top 5 Produits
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
        FROM product_stats ORDER BY total_revenue DESC LIMIT 5
    ) t1
    UNION ALL
    SELECT * FROM (
        SELECT 'TOP_MARGIN' AS ranking_type, product_name, total_revenue, gross_margin
        FROM product_stats ORDER BY gross_margin DESC LIMIT 5
    ) t2;

    -- Top 5 Fournisseurs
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

    -- Vue prévisions
    CREATE OR REPLACE VIEW dashboard_forecast AS
    SELECT
        f.date,
        DATE_FORMAT(f.date, '%Y-%u') AS week,
        DATE_FORMAT(f.date, '%Y-%m') AS month,
        SUM(f.predicted_sales) AS predicted_sales
    FROM sales_forecasts f
    GROUP BY f.date, week, month
    ORDER BY f.date;

    -- Monitoring pipeline
    CREATE OR REPLACE VIEW dashboard_pipeline_runs AS
    WITH stats AS (
        SELECT
            DATE(started_at) AS run_date,
            run_type,
            COUNT(*) AS total_runs,
            SUM(CASE WHEN status = 'OK' THEN 1 ELSE 0 END) AS success_runs,
            SUM(CASE WHEN status = 'FAIL' THEN 1 ELSE 0 END) AS failed_runs,
            ROUND(SUM(CASE WHEN status = 'OK' THEN 1 ELSE 0 END) / COUNT(*) * 100, 2) AS success_rate,
            ROUND(AVG(duration_seconds), 2) AS avg_duration
        FROM pipeline_runs
        GROUP BY DATE(started_at), run_type
    )
    SELECT 
        s.run_date, s.run_type, s.total_runs, s.success_runs, s.failed_runs,
        s.success_rate, s.avg_duration,
        pr.status AS last_status, pr.started_at AS last_started_at, pr.finished_at AS last_finished_at
    FROM stats s
    JOIN LATERAL (
        SELECT status, started_at, finished_at
        FROM pipeline_runs pr
        WHERE pr.run_type = s.run_type AND DATE(pr.started_at) = s.run_date
        ORDER BY pr.started_at DESC LIMIT 1
    ) pr ON TRUE
    ORDER BY s.run_date DESC, s.run_type;
""")

# ============ FONCTION ==============
def refresh_views():
    print("🚀 Rafraîchissement des vues dashboard...")

    statements = [
        stmt.strip() for stmt in SQL_VIEWS.split(";")
        if stmt.strip() and not stmt.strip().startswith("--")
    ]

    with engine.begin() as conn:
        for stmt in statements:
            try:
                conn.execute(text(stmt))
                match = re.search(r"VIEW\s+([a-zA-Z0-9_]+)", stmt, re.IGNORECASE)
                view_name = match.group(1) if match else stmt[:40]
                print(f"✅ Vue recréée : {view_name}")
            except SQLAlchemyError as e:
                print(f"\n❌ Erreur SQL : {e}")
                print(f"👉 Statement : {stmt[:120]}...\n")

    print("🎉 Toutes les vues ont été mises à jour.")

# ============ ENTRYPOINT ==============
if __name__ == "__main__":
    refresh_views()
