#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
======================================================================
📊 Script : refresh_dashboard_views.py (Délice’Go v10.4 Stable ✅)
----------------------------------------------------------------------
Régénère toutes les vues Dashboard (`dashboard_*`) à partir du fichier :
    backend/models/sql/migrate_dashboard_views_v10_4.sql

🎯 Utilisation :
 - Appelé automatiquement à la fin du pipeline (run_pipeline.py)
 - Peut être exécuté manuellement via CLI :
       PYTHONPATH=. python3 backend/scripts/refresh_dashboard_views.py

Fonctionnalités :
 - Lecture du fichier SQL (multi-commande)
 - Exécution via SQLAlchemy Engine
 - Journalisation complète
======================================================================
"""

from __future__ import annotations
import os
import sys
import logging
from sqlalchemy import text
from dotenv import load_dotenv

# ============================================================
# 🧩 Configuration des chemins
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))          # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))    # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))  # racine projet

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

from backend.db import engine  # ⚙️ Connexion SQLAlchemy globale

# ============================================================
# 🧾 Configuration du logging
# ============================================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

SQL_FILE = os.path.join(BACKEND_DIR, "models", "sql", "migrate_dashboard_views_v10_4.sql")


# ============================================================
# 🧠 Fonction principale
# ============================================================
def refresh_views():
    """Régénère toutes les vues Dashboard à partir du script SQL."""
    if not os.path.exists(SQL_FILE):
        logging.error(f"❌ Fichier SQL introuvable : {SQL_FILE}")
        return False

    logging.info("==============================================================")
    logging.info("🚀 Rafraîchissement des vues Dashboard Inpulse-AI Clone")
    logging.info("--------------------------------------------------------------")
    logging.info(f"📁 Fichier : {SQL_FILE}")
    logging.info("==============================================================")

    try:
        with open(SQL_FILE, "r", encoding="utf-8") as f:
            sql_content = f.read()

        statements = [stmt.strip() for stmt in sql_content.split(";") if stmt.strip()]
        success_count = 0

        with engine.connect() as conn:
            for stmt in statements:
                try:
                    conn.execute(text(stmt))
                    success_count += 1
                except Exception as e:
                    logging.warning(f"⚠️ Erreur lors de l’exécution : {e}")
            conn.commit()

        logging.info("==============================================================")
        logging.info(f"✅ {success_count} commandes SQL exécutées avec succès.")
        logging.info("🏁 Vues Dashboard régénérées (v10.4 Stable).")
        logging.info("==============================================================")
        return True

    except Exception as e:
        logging.error(f"💥 Erreur lors du rafraîchissement des vues : {e}", exc_info=True)
        return False


# ============================================================
# 🧪 Mode CLI
# ============================================================
if __name__ == "__main__":
    ok = refresh_views()
    if ok:
        print("✅ Rafraîchissement des vues Dashboard terminé avec succès.")
    else:
        print("💥 Erreur lors du rafraîchissement des vues Dashboard.")
