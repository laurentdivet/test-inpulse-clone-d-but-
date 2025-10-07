#!/usr/bin/env python3
"""
============================================================
Script : refresh_views.py
------------------------------------------------------------
🎯 Rafraîchit les vues SQL utilisées par le dashboard Inpulse-AI Clone.

Objectif :
- Mettre à jour ou recréer les vues clés du dashboard après chaque run du pipeline.
- Assurer des résultats cohérents pour les indicateurs (ventes, marges, etc.).

Structure :
1️⃣ Connexion MySQL via SQLAlchemy
2️⃣ Exécution idempotente des requêtes CREATE OR REPLACE VIEW
3️⃣ Journalisation complète (console + fichier log)
============================================================
"""

import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
from core.logger import get_logger  # ✅ import absolu corrigé

# ============================================================
# ⚙️ Configuration & environnement
# ============================================================
log = get_logger("dashboard_refresh")
load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ============================================================
# 🧩 VUES DASHBOARD À RAFRAÎCHIR
# ============================================================
VIEWS_SQL = [
    (
        "dashboard_sales_daily",
        """
        CREATE OR REPLACE VIEW dashboard_sales_daily AS
        SELECT 
            DATE(o.order_date) AS day,
            SUM(oi.quantity) AS total_qty,
            SUM(oi.total_price) AS total_revenue
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.id
        GROUP BY DATE(o.order_date)
        ORDER BY day;
        """,
    ),
    (
        "dashboard_top_products",
        """
        CREATE OR REPLACE VIEW dashboard_top_products AS
        SELECT 
            m.name AS product_name,
            SUM(oi.quantity) AS qty_sold,
            SUM(oi.total_price) AS total_revenue
        FROM order_items oi
        JOIN menu_items m ON m.id = oi.menu_item_id
        GROUP BY m.name
        ORDER BY total_revenue DESC
        LIMIT 10;
        """,
    ),
]

# ============================================================
# 🚀 Fonction principale
# ============================================================
def refresh_views() -> bool:
    """
    Rafraîchit toutes les vues du dashboard définies dans VIEWS_SQL.
    Retourne True si succès, False sinon.
    """
    try:
        engine = create_engine(DATABASE_URL, future=True)
        with engine.begin() as conn:
            for name, sql in VIEWS_SQL:
                log.info(f"🔄 Rafraîchissement de la vue : {name}")
                conn.execute(text(sql))
            log.info("✅ Toutes les vues du dashboard ont été actualisées avec succès.")
        return True

    except Exception as e:
        log.error(f"💥 Échec du rafraîchissement des vues SQL : {e}")
        return False


# ============================================================
# 🧪 Exécution directe (CLI)
# ============================================================
if __name__ == "__main__":
    success = refresh_views()
    if success:
        print("✅ Dashboard views refreshed successfully.")
    else:
        print("❌ Dashboard refresh failed.")
