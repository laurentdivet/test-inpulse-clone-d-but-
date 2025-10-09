# -*- coding: utf-8 -*-
"""
============================================================
Alembic Environment — Inpulse-AI Clone
------------------------------------------------------------
Ce fichier gère les migrations de schéma via Alembic.

Fonctionnalités :
  ✅ Lecture automatique des variables d’environnement (.env)
  ✅ Détection dynamique des chemins (PYTHONPATH)
  ✅ Chargement complet des modèles SQLAlchemy (via backend.models)
  ✅ Connexion MySQL conforme au projet Inpulse-AI Clone
============================================================
"""

from __future__ import annotations

import os
import sys
from logging.config import fileConfig
from typing import Any

from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlalchemy.engine import Connection
from dotenv import load_dotenv

# ============================================================
# 🧭 Détection des chemins du projet
# env.py est dans backend/alembic/, on ajoute backend/ et la racine projet.
# ============================================================
ALEMBIC_DIR = os.path.abspath(os.path.dirname(__file__))                  # backend/alembic
BACKEND_DIR = os.path.abspath(os.path.join(ALEMBIC_DIR, ".."))            # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))           # racine repo

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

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
# On charge *une seule* porte d'entrée: backend.models
#  - backend/models/__init__.py doit importer tous les modèles (Store, User, ...)
#  - Ça évite les erreurs de nommage (store vs stores, menu_item vs menu_items, etc.)
# ============================================================
try:
    from backend.db import Base  # noqa: E402
    from backend import models as _models  # noqa: F401,E402  (force le chargement de tous les modèles)

    target_metadata = Base.metadata
    print(f"✅ Modèles chargés avec succès — Connexion : {DATABASE_URL}")
except Exception as e:
    # Ici, on préfère échouer bruyamment pour éviter une autogénération vide.
    print(f"❌ Erreur lors du chargement des modèles : {e}")
    raise

# ============================================================
# 🧹 Filtrage optionnel des objets (éviter la table interne alembic_version)
# ============================================================
def _include_object(obj: Any, name: str, type_: str, reflected: bool, compare_to: Any) -> bool:
    # Ignore la table interne d’Alembic
    if type_ == "table" and name == "alembic_version":
        return False
    return True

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
        include_object=_include_object,
        compare_type=True,            # détecte les changements de type (ex: BOOLEAN → TINYINT)
        compare_server_default=True,  # détecte les DEFAULT côté serveur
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

    with connectable.connect() as connection:  # type: Connection
        print(f"✅ Connexion à la base établie avec succès : {DATABASE_URL}")
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_object=_include_object,
            compare_type=True,
            compare_server_default=True,
            render_as_batch=False,  # MySQL n'a pas besoin du mode batch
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
