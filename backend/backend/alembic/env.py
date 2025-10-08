# -*- coding: utf-8 -*-
"""
============================================================
Alembic Environment — Inpulse-AI Clone
------------------------------------------------------------
Ce fichier gère les migrations de schéma via Alembic.

Fonctionnalités :
  ✅ Lecture automatique des variables d’environnement (.env)
  ✅ Détection dynamique du backend (ajout au PYTHONPATH)
  ✅ Chargement complet des modèles SQLAlchemy
  ✅ Connexion MySQL conforme au projet Inpulse-AI Clone
============================================================
"""

import os
import sys
from logging.config import fileConfig
from dotenv import load_dotenv
from sqlalchemy import engine_from_config, pool
from alembic import context

# ============================================================
# 🧭 Détection des chemins du projet
# ============================================================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

# --- Force l’ajout des chemins au PYTHONPATH ---
for path in (PROJECT_ROOT, BACKEND_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

# ============================================================
# ⚙️ Configuration Alembic
# ============================================================
config = context.config
if config.config_file_name:
    fileConfig(config.config_file_name)

# ============================================================
# 🌍 Chargement du fichier .env
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
    print(f"🔎 Variables d’environnement chargées depuis : {dotenv_backend}")
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)
    print(f"🔎 Variables d’environnement chargées depuis : {dotenv_root}")
else:
    print("⚠️ Aucun fichier .env trouvé. Utilisation des variables système.")

# ============================================================
# 💾 Configuration de la base de données
# ============================================================
DB_USER = os.getenv("DB_USER", "inpulse")
DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
config.set_main_option("sqlalchemy.url", DATABASE_URL)

# ============================================================
# 📦 Import des modèles SQLAlchemy
# ============================================================
try:
    from backend.db import Base
    from backend import models  # charge tous les modèles (__init__.py)
    # Imports explicites pour garantir la détection
    from backend.models.pipeline_run import PipelineRun
    from backend.models.sales_forecast import SalesForecast
    from backend.models.forecast_details import ForecastDetail
    from backend.models.menu_item import MenuItem
    from backend.models.store import Store
    from backend.models.suppliers import Supplier

    target_metadata = Base.metadata
    print(f"✅ Connexion à la base établie avec succès : {DATABASE_URL}")

except Exception as e:
    print(f"❌ Erreur lors de l'import des modèles : {e}")
    target_metadata = None

# ============================================================
# 🔄 Fonctions de migration
# ============================================================
def run_migrations_offline() -> None:
    """Exécute les migrations en mode offline (sans connexion DB réelle)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Exécute les migrations en mode online (avec connexion à la DB)."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,           # compare les changements de type
            compare_server_default=True, # compare les valeurs par défaut
        )
        with context.begin_transaction():
            context.run_migrations()

# ============================================================
# 🚀 Point d’entrée Alembic
# ============================================================
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
