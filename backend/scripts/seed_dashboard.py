#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Script : seed_dashboard.py
------------------------------------------------------------
💾 Insère un jeu de données de démonstration dans les vues /
tables Dashboard :
  - dashboard_global
  - dashboard_totals
  - dashboard_products_top5
  - dashboard_suppliers_top5
  - dashboard_forecast_trend
============================================================
"""

import os
from sqlalchemy import text
from backend.db import SessionLocal, engine
from dotenv import load_dotenv

# === Charger les variables d'environnement ===
load_dotenv()
SQL_PATH = os.path.join("backend", "models", "sql", "dashboard_seed.sql")

def seed_dashboard():
    print(f"🔎 Exécution du seed dashboard : {SQL_PATH}")
    with open(SQL_PATH, "r", encoding="utf-8") as f:
        sql_script = f.read()

    with engine.begin() as conn:
        for statement in sql_script.split(";"):
            stmt = statement.strip()
            if stmt:
                conn.execute(text(stmt))
    print("✅ Jeu de données Dashboard inséré avec succès.")

if __name__ == "__main__":
    seed_dashboard()
