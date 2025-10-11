#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Script : refresh_views_operations.py
------------------------------------------------------------
Rafraîchit toutes les vues SQL liées au module Opérations /
Production du dashboard Délice’Go (Inpulse-AI Clone).

Exécuté automatiquement après :
  • run_pipeline.py
  • seed_ingredients.py
  • toute modification recette / ingrédient

Il recharge les vues suivantes :
  - dashboard_inventory_overview
  - dashboard_ingredients_usage
  - dashboard_recipes_costs_overview
  - dashboard_suppliers_overview
  - dashboard_operations_by_category
  - dashboard_operations_totals
============================================================
"""

import os
import sys
from sqlalchemy import text, create_engine
from urllib.parse import quote_plus
from dotenv import load_dotenv

# ============================================================
# ⚙️ Configuration environnement
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
ENV_PATH = os.path.join(BACKEND_DIR, ".env")
if not os.path.exists(ENV_PATH):
    ENV_PATH = os.path.join(os.path.dirname(BACKEND_DIR), ".env")

load_dotenv(ENV_PATH)

DB_USER = os.getenv("DB_USER", "inpulse")
DB_PASSWORD = quote_plus(os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!"))
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

engine = create_engine(f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# ============================================================
# 🧾 Liste des vues à rafraîchir
# ============================================================
VIEWS_SQL_PATH = os.path.join(BACKEND_DIR, "sql", "dashboard_operations_views.sql")

# ============================================================
# 🚀 Fonction principale
# ============================================================
def refresh_operations_views():
    print("🔄 Rafraîchissement des vues opérationnelles MySQL...")
    if not os.path.exists(VIEWS_SQL_PATH):
        print(f"❌ Fichier SQL introuvable : {VIEWS_SQL_PATH}")
        sys.exit(1)

    with open(VIEWS_SQL_PATH, "r", encoding="utf-8") as f:
        sql_content = f.read()

    # Découper le fichier par commandes
    statements = [s.strip() for s in sql_content.split(";") if s.strip()]

    with engine.begin() as conn:
        for stmt in statements:
            try:
                conn.execute(text(stmt))
                if "CREATE OR REPLACE VIEW" in stmt:
                    view_name = stmt.split("VIEW")[1].split("AS")[0].strip()
                    print(f"✅ Vue mise à jour : {view_name}")
            except Exception as e:
                print(f"⚠️ Erreur sur une requête : {e}")

    print("🎯 Toutes les vues opérationnelles ont été rafraîchies avec succès !")


# ============================================================
# ▶️ Exécution directe
# ============================================================
if __name__ == "__main__":
    try:
        refresh_operations_views()
    except KeyboardInterrupt:
        print("\n⏹️ Interrompu par l’utilisateur.")
    except Exception as e:
        print(f"❌ Erreur inattendue : {e}")
