#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
======================================================================
📊 Script : refresh_dashboard_views.py (Délice’Go v10.5 Stable ✅)
----------------------------------------------------------------------
Régénère toutes les vues Dashboard (`dashboard_*`) à partir du fichier :
    backend/models/sql/migrate_dashboard_views_v10_4.sql

🎯 Utilisation :
 - Appelé automatiquement à la fin du pipeline (run_pipeline.py)
 - Peut être exécuté manuellement via CLI :
       PYTHONPATH=. python3 backend/scripts/refresh_dashboard_views.py

Fonctionnalités :
 - Lecture du fichier SQL multi-commande
 - Exécution transactionnelle via SQLAlchemy Engine
 - Journalisation complète et horodatée
======================================================================
"""

from __future__ import annotations
import os
import sys
import logging
from sqlalchemy import text
from dotenv import load_dotenv

# ============================================================
# 🧩 Préparation du contexte
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))           # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))     # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))   # racine projet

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
# 🧾 Logging global
# ============================================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("refresh_dashboard_views")

SQL_FILE = os.path.join(BACKEND_DIR, "models", "sql", "migrate_dashboard_views_v10_4.sql")

# ============================================================
# 🧠 Fonction principale
# ============================================================
def refresh_dashboard_views() -> bool:
    """Régénère toutes les vues Dashboard depuis le fichier SQL dédié."""
    if not os.path.exists(SQL_FILE):
        logger.error(f"❌ Fichier SQL introuvable : {SQL_FILE}")
        return False

    logger.info("=" * 60)
    logger.info("🚀 Rafraîchissement des vues Dashboard Inpulse-AI Clone")
    logger.info("-" * 60)
    logger.info(f"📁 Fichier : {SQL_FILE}")
    logger.info("=" * 60)

    try:
        with open(SQL_FILE, "r", encoding="utf-8") as f:
            sql_content = f.read()

        statements = [stmt.strip() for stmt in sql_content.split(";") if stmt.strip()]
        success_count = 0

        with engine.begin() as conn:
            for stmt in statements:
                try:
                    conn.execute(text(stmt))
                    success_count += 1
                except Exception as e:
                    logger.warning(f"⚠️ Erreur lors de l’exécution SQL : {e}")

        logger.info("=" * 60)
        logger.info(f"✅ {success_count} commandes SQL exécutées avec succès.")
        logger.info("🏁 Vues Dashboard régénérées (v10.4 Stable).")
        logger.info("=" * 60)
        return True

    except Exception as e:
        logger.error(f"💥 Erreur critique lors du rafraîchissement : {e}", exc_info=True)
        return False


# ============================================================
# 🧪 Mode CLI
# ============================================================
if __name__ == "__main__":
    if refresh_dashboard_views():
        print("✅ Rafraîchissement des vues Dashboard terminé avec succès.")
    else:
        print("💥 Erreur lors du rafraîchissement des vues Dashboard.")
