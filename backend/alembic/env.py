"""
Alembic configuration — Inpulse-AI Clone
----------------------------------------
Ce fichier gère les migrations de schéma via Alembic.
Il lit automatiquement la configuration de la base MySQL
depuis ton fichier .env et charge tous les modèles SQLAlchemy.
"""

import os
import sys
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
from dotenv import load_dotenv

# ==========================================================
# 🚀 Initialisation et chargement du contexte
# ==========================================================

# Base du projet (backend/)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))

# Charger les variables d’environnement
ENV_PATH = os.path.join(BASE_DIR, ".env")
if os.path.exists(ENV_PATH):
    load_dotenv(ENV_PATH)
else:
    print(f"⚠️  Aucun fichier .env trouvé à {ENV_PATH}, "
          f"on utilisera les variables système.")

# Ajouter backend/ au PYTHONPATH pour les imports
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

# ==========================================================
# 📦 Imports du projet
# ==========================================================
try:
    from db import Base
    import models  # charge tous les modèles SQLAlchemy
except Exception as e:
    print(f"❌ Erreur lors de l'import des modèles : {e}")
    sys.exit(1)

# ==========================================================
# ⚙️ Configuration Alembic
# ==========================================================
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Lecture des infos de connexion depuis le .env
DB_USER = os.getenv("DB_USER", "inpulse_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

# Construction dynamique de l’URL SQLAlchemy
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Injection dans la configuration Alembic
config.set_main_option("sqlalchemy.url", DATABASE_URL)

# Métadonnées pour la détection automatique des différences
target_metadata = Base.metadata

# ==========================================================
# 🔄 Fonctions de migration
# ==========================================================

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
    """Exécute les migrations en mode online (avec connexion réelle à la DB)."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,     # ✅ compare aussi les changements de type
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


# ==========================================================
# 🚀 Point d’entrée principal
# ==========================================================
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
