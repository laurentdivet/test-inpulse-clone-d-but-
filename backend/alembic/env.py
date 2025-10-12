#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Alembic ENV — Version stable (v1.1-schema-stable)
------------------------------------------------------------
Configure le contexte Alembic pour exécuter les migrations
dans le projet Inpulse-AI Clone :
- charge les variables d'environnement (.env)
- importe la base et les modèles ORM
- exécute les migrations online/offline
============================================================
"""

import os
import sys
from logging.config import fileConfig
from sqlalchemy import pool
from alembic import context
from dotenv import load_dotenv

# ============================================================
# 📦 Configuration des chemins
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))           # backend/alembic
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))     # backend/
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, "..")) # racine du projet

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
# 🔧 Import de la base et des modèles
# ============================================================
try:
    from backend.db import Base, engine

    # ✅ Import explicite des modèles ORM (aucun module inexistant)
    from backend.models import (
        customer,
        dashboard_suppliers,
        forecast_detail,      # ✅ fichier correct, singulier
        ingredients,
        inventory_items,
        menu_item,
        order_items,
        orders,
        pipeline_run,
        purchase,
        recipe_ingredients,
        recipes,
        sales,
        sales_forecast,
        store,
        supplier,
        supplier_items,
        supplier_orders,
        user,
        weather_data,
    )

    SQLALCHEMY_DATABASE_URL = str(engine.url)

except Exception as e:
    print(f"❌ Erreur lors de l'import des modèles : {e}")
    Base = None
    engine = None
    SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

# ============================================================
# ⚙️ Configuration Alembic
# ============================================================
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Métadonnées SQLAlchemy (pour l'autogénération)
target_metadata = Base.metadata if Base else None

# ============================================================
# 🚀 Exécution des migrations
# ============================================================
def run_migrations_offline():
    """Mode offline — exécute les migrations sans connexion DB."""
    url = SQLALCHEMY_DATABASE_URL or os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("❌ DATABASE_URL non défini dans l'environnement.")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Mode online — se connecte à la DB et exécute les migrations."""
    if engine is None:
        raise RuntimeError("❌ Impossible d'initialiser SQLAlchemy engine.")
    connectable = engine

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
