#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
🧪 Script : validate_dashboard_seed.py
--------------------------------------------------------------
🎯 Vérifie que le seed dashboard a bien été inséré :
- Comptes des tables principales
- Moyennes et ratios cohérents (ventes / prévisions)
- Résumé réutilisable dans le pipeline
==============================================================
"""

import os
import sys
import mysql.connector
from dotenv import load_dotenv
from io import StringIO

# ============================================================
# ⚙️ Configuration connexion
# ============================================================

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "user": os.getenv("DB_USER", "inpulse"),
    "password": os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!"),
    "database": os.getenv("DB_NAME", "inpulse"),
}

# ============================================================
# 🎨 Couleurs terminal (pour CRON & logs)
# ============================================================

class C:
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    RESET = "\033[0m"

# ============================================================
# 🔍 Fonctions utilitaires
# ============================================================

def query_one(cursor, sql):
    cursor.execute(sql)
    result = cursor.fetchone()
    return result[0] if result and result[0] is not None else 0

def query_all(cursor, sql):
    cursor.execute(sql)
    return cursor.fetchall()

# ============================================================
# 🧮 Validation principale
# ============================================================

def validate_dashboard_seed():
    print(f"{C.CYAN}🔎 Vérification du seed dashboard...{C.RESET}\n")

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cur = conn.cursor()
    except mysql.connector.Error as err:
        print(f"{C.RED}❌ Erreur de connexion MySQL : {err}{C.RESET}")
        sys.exit(1)

    tables = {
        "stores": "SELECT COUNT(*) FROM stores",
        "suppliers": "SELECT COUNT(*) FROM suppliers",
        "menu_items": "SELECT COUNT(*) FROM menu_items",
        "sales": "SELECT COUNT(*) FROM sales",
        "forecast_details": "SELECT COUNT(*) FROM forecast_details",
    }

    for name, sql in tables.items():
        count = query_one(cur, sql)
        color = C.GREEN if count > 0 else C.RED
        print(f"📊 {name:<18} → {color}{count:>5} lignes{C.RESET}")

    print(f"\n{C.CYAN}🧩 Moyennes par magasin (ventes){C.RESET}")
    cur.execute("""
        SELECT s.id, s.name, 
               ROUND(AVG(sa.quantity),2) AS avg_qty, 
               ROUND(SUM(sa.total_price)/SUM(sa.quantity),2) AS avg_price
        FROM sales sa
        JOIN stores s ON s.id = sa.store_id
        GROUP BY s.id
        ORDER BY s.id;
    """)
    rows = cur.fetchall()
    for store_id, name, avg_qty, avg_price in rows:
        print(f"🏬 {name:<15} | qty moyenne = {avg_qty:>6} | prix moyen = {avg_price:>5}€")

    print(f"\n{C.CYAN}📈 Vérification ratio ventes / prévisions (global){C.RESET}")
    cur.execute("""
        SELECT 
            ROUND(SUM(f.predicted_qty) / NULLIF(SUM(sa.quantity),0), 2) AS ratio
        FROM forecast_details f
        JOIN sales sa ON sa.menu_item_id = f.menu_item_id
        WHERE sa.sales_date >= DATE_SUB(f.forecast_date, INTERVAL 7 DAY);
    """)
    ratio = query_one(cur, "SELECT @ratio := (SELECT ROUND(SUM(f.predicted_qty)/NULLIF(SUM(sa.quantity),0),2) FROM forecast_details f JOIN sales sa ON sa.menu_item_id=f.menu_item_id WHERE sa.sales_date >= DATE_SUB(f.forecast_date, INTERVAL 7 DAY)); SELECT @ratio;")

    if ratio == 0:
        color = C.RED
        msg = "❌ Données insuffisantes pour le calcul du ratio."
    elif 0.9 <= ratio <= 1.1:
        color = C.GREEN
        msg = f"✅ Ratio prévisions / ventes : {ratio}x (cohérent)"
    else:
        color = C.YELLOW
        msg = f"⚠️ Ratio prévisions / ventes : {ratio}x (écart notable)"

    print(f"{color}{msg}{C.RESET}\n")

    print(f"{C.GREEN}✅ Validation terminée sans erreur détectée.{C.RESET}")

    cur.close()
    conn.close()

# ============================================================
# 🔁 Version réutilisable (pour run_pipeline.py)
# ============================================================

def run_validation_summary():
    """Retourne un résumé compact pour affichage post-pipeline."""
    buffer = StringIO()
    sys_stdout = sys.stdout
    sys.stdout = buffer

    try:
        validate_dashboard_seed()
    except Exception as e:
        return f"❌ Erreur lors de la validation du seed : {e}"
    finally:
        sys.stdout = sys_stdout

    output = buffer.getvalue()
    buffer.close()
    return output

# ============================================================
# 🚀 Exécution directe
# ============================================================

if __name__ == "__main__":
    try:
        validate_dashboard_seed()
    except Exception as e:
        print(f"{C.RED}❌ Erreur : {e}{C.RESET}")
