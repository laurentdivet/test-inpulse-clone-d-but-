#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📊 Script : refresh_views.py  (v1.2-stable)
--------------------------------------------------------------
Régénère toutes les vues SQL du dashboard Inpulse-AI Clone.

Utilisé par :
  - run_pipeline.py (tâches automatiques)
  - cron jobs (rafraîchissement nocturne)
  - exécution manuelle via CLI

💡 Ces vues alimentent :
    - Produits top 5
    - Fournisseurs top 5
    - KPIs globaux (overview)
    - Tendances CA réel / prévisionné
==============================================================
"""

import os
import sys
import traceback
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv
from datetime import datetime

# ============================================================
# 🧩 Bloc d’en-tête standard
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ============================================================
# ⚙️ Chargement du .env
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 🧮 Construction URL MySQL
# ============================================================
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    DB_USER = os.getenv("DB_USER", "inpulse")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!")
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "inpulse")
    DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ============================================================
# 🔗 Connexion base
# ============================================================
try:
    engine = create_engine(DATABASE_URL, echo=False, future=True)
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    print(f"✅ Connexion DB OK : {DATABASE_URL}")
except Exception as e:
    print(f"❌ Impossible de se connecter à la base : {e}")
    sys.exit(1)

# ============================================================
# 📂 Fichier SQL des vues
# ============================================================
# Aligner avec les attentes des tests (colonnes forecast_date, total_predicted_*).
# Utiliser le même script SQL que refresh_dashboard_views.py
SQL_FILE = os.path.join(BACKEND_DIR, "models", "sql", "migrate_dashboard_views_v10_4.sql")
if not os.path.exists(SQL_FILE):
    print(f"❌ Fichier SQL introuvable : {SQL_FILE}")
    sys.exit(1)

# ============================================================
# 🚀 Rafraîchissement des vues SQL
# ============================================================
def refresh_views() -> None:
    """Recharge le script SQL principal des vues dashboard."""
    print("\n==============================================================")
    print("🚀 Rafraîchissement des vues Dashboard Inpulse-AI Clone")
    print("--------------------------------------------------------------")
    print(f"📁 Fichier : {SQL_FILE}")
    print(f"🕐 Démarrage : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("==============================================================\n")

    try:
        with open(SQL_FILE, "r", encoding="utf-8") as f:
            sql_script = f.read()

        # Nettoyage basique des commentaires et espaces
        sql_script = "\n".join(
            line for line in sql_script.splitlines() if not line.strip().startswith("--")
        ).strip()

        with engine.begin() as conn:
            for statement in sql_script.split(";"):
                stmt = statement.strip()
                if stmt:
                    conn.execute(text(stmt))

        print("✅ Vues Dashboard régénérées avec succès.")
    except SQLAlchemyError as e:
        print(f"❌ Erreur SQLAlchemy : {e}")
        traceback.print_exc(limit=1)
    except Exception as e:
        print(f"💥 Erreur inattendue : {e}")
        traceback.print_exc(limit=1)

    print("\n==============================================================")
    print(f"🏁 Terminé à {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("==============================================================\n")

# ============================================================
# 🧩 Entrée CLI
# ============================================================
if __name__ == "__main__":
    try:
        refresh_views()
    except KeyboardInterrupt:
        print("\n🛑 Interruption utilisateur.")
        sys.exit(130)
    except Exception as e:
        print(f"💥 Erreur critique : {e}")
        traceback.print_exc()
        sys.exit(1)
