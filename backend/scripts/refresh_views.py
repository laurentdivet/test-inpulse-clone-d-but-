#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
🧱 Script : refresh_views.py
--------------------------------------------------------------
Régénère toutes les vues SQL du dashboard Inpulse-AI Clone.

Utilisé par :
  - run_pipeline.py (tâches automatiques)
  - cron jobs (rafraîchissement nocturne)
  - exécution manuelle via CLI

💡 Ces vues alimentent :
    - Produits top 5
    - Fournisseurs top 5
    - Clients top 5
    - Prévisions (overview / by item)
    - Historique des pipelines
    - Vue sales_aggregates (agrégats de ventes)
==============================================================
"""

import os
import re
import sys
import traceback
from sqlalchemy import text, create_engine
from sqlalchemy.exc import SQLAlchemyError, OperationalError
from dotenv import load_dotenv

# ============================================================
# 🧩 Bloc d’en-tête standard (chemins & environnement)
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ============================================================
# ⚙️ Chargement du fichier .env
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 🧮 Construction de l’URL de base de données
# ============================================================
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    DB_USER = os.getenv("DB_USER", "inpulse")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!")
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "inpulse")
    DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Fallback SQLite local (tests sans MySQL)
if not DATABASE_URL.startswith("mysql"):
    DATABASE_URL = "sqlite+pysqlite:///:memory:"

# ============================================================
# 🔗 Création du moteur SQLAlchemy
# ============================================================
try:
    engine = create_engine(DATABASE_URL, echo=False, future=True)
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    print(f"✅ Connexion DB OK : {DATABASE_URL}")
except Exception as e:
    print(f"❌ Impossible de se connecter à la base ({DATABASE_URL}) : {e}")
    sys.exit(1)

# ============================================================
# 📂 Répertoire contenant les fichiers SQL des vues
# ============================================================
VIEWS_DIR = os.path.join(BACKEND_DIR, "sql", "views")
VIEW_FILES = [
    "dashboard_totals.sql",
    "dashboard_products_top5.sql",
    "dashboard_suppliers_top5.sql",
    "dashboard_customers_top5.sql",
    "dashboard_forecasts_overview.sql",
    "dashboard_forecasts_by_item.sql",
    "dashboard_pipeline_runs.sql",
]

# ============================================================
# 🧠 Lecture & nettoyage des fichiers SQL
# ============================================================
def load_sql_view(filepath: str) -> str:
    """Charge le contenu d’un fichier SQL et nettoie les espaces, commentaires et erreurs fréquentes."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read().strip()

        # Supprimer les commentaires SQL
        content = re.sub(r"--.*", "", content)
        content = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
        content = re.sub(r"\s+", " ", content).strip()

        # Correction automatique : compatibilité ForecastDetail
        content = content.replace("fd.date", "fd.forecast_date")

        return content
    except FileNotFoundError:
        print(f"⚠️ Fichier introuvable : {filepath}")
        return ""
    except Exception as e:
        print(f"⚠️ Erreur lecture SQL ({filepath}) : {e}")
        return ""

# ============================================================
# 🧱 Vue fondamentale : sales_aggregates
# ============================================================
SALES_AGGREGATES_VIEW = """
CREATE OR REPLACE ALGORITHM=UNDEFINED
DEFINER=CURRENT_USER
SQL SECURITY INVOKER
VIEW sales_aggregates AS
SELECT
    s.sale_date         AS sale_date,
    s.store_id,
    s.menu_item_id,
    m.name              AS menu_item_name,
    SUM(s.quantity)     AS total_qty,
    SUM(s.revenue)      AS total_revenue,
    AVG(s.gross_margin) AS avg_margin
FROM sales s
LEFT JOIN menu_items m ON m.id = s.menu_item_id
GROUP BY s.sale_date, s.store_id, s.menu_item_id, m.name;
"""

# ============================================================
# 🚀 Rafraîchissement des vues SQL
# ============================================================
def refresh_views() -> None:
    """Supprime et recrée toutes les vues SQL du dashboard."""
    print("\n🚀 Rafraîchissement des vues SQL du dashboard...\n")
    success, total = 0, len(VIEW_FILES) + 1  # +1 pour sales_aggregates

    if not os.path.isdir(VIEWS_DIR):
        print(f"⚠️ Dossier des vues introuvable : {VIEWS_DIR}")
        os.makedirs(VIEWS_DIR, exist_ok=True)

    with engine.begin() as conn:
        # Étape 1 — Vue sales_aggregates
        try:
            conn.execute(text("DROP VIEW IF EXISTS `sales_aggregates`;"))
            conn.execute(text(SALES_AGGREGATES_VIEW))
            print("✅ Vue recréée : sales_aggregates")
            success += 1
        except Exception as e:
            print(f"❌ Erreur sur sales_aggregates : {e}")

        # Étape 2 — Les autres vues du dossier SQL
        for filename in VIEW_FILES:
            filepath = os.path.join(VIEWS_DIR, filename)
            sql_content = load_sql_view(filepath)

            if not sql_content:
                print(f"⏭️ Vue ignorée (vide ou absente) : {filename}")
                continue

            # Extraire le nom de la vue
            match = re.search(r"VIEW\s+([a-zA-Z0-9_]+)", sql_content, re.IGNORECASE)
            view_name = match.group(1) if match else filename.replace(".sql", "")

            try:
                conn.execute(text(f"DROP VIEW IF EXISTS `{view_name}`;"))
                conn.execute(text(sql_content))
                print(f"✅ Vue recréée : {view_name}")
                success += 1
            except (OperationalError, SQLAlchemyError) as e:
                print(f"❌ Erreur SQL ({view_name}) : {e}")
                traceback.print_exc(limit=1)
            except Exception as e:
                print(f"💥 Erreur inattendue ({view_name}) : {e}")
                traceback.print_exc(limit=1)

    print("\n==============================================================")
    print(f"🎯 Résumé : {success}/{total} vues mises à jour avec succès.")
    if success < total:
        print("⚠️ Certaines vues n’ont pas pu être régénérées.")
    else:
        print("🎉 Toutes les vues SQL ont été régénérées avec succès.")
    print("🏁 Rafraîchissement terminé.")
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
