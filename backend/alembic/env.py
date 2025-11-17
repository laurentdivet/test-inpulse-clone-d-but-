#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Alembic ENV — Version stable (v1.3)
------------------------------------------------------------
Configuration Alembic pour Délice’Go / Inpulse-AI Clone :
 - utilise la vraie Base unique (backend.core.database)
 - force le chargement de tous les modèles ORM
 - autogénération fonctionnelle (compare_type + server_default)
 - support .env propre
============================================================
"""

from __future__ import annotations

import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from dotenv import load_dotenv

# ============================================================
# 📦 Chemins
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))       # backend/alembic
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..")) # backend/
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

# Ajout au PYTHONPATH
for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# ============================================================
# ⚙️ Chargement .env (sans override)
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend, override=False)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root, override=False)

# ============================================================
# 🔧 Import Base & models
# ============================================================
try:
    # ⚠️ La vraie Base unique
    from backend.core.database import Base, engine

    # ⚠️ Force le chargement de TOUS les modèles ORM
    import backend.models  # noqa: F401

    DATABASE_URL = str(engine.url)

except Exception as e:
    print(f"❌ Erreur lors du chargement Base/engine/models : {e}")
    raise

# ============================================================
# ⚙️ Configuration Alembic
# ============================================================
config = context.config

# Logging Alembic
if config.config_file_name:
    fileConfig(config.config_file_name)

# Métadonnées pour autogénération
target_metadata = Base.metadata

# ============================================================
# 🚀 MIGRATIONS OFFLINE
# ============================================================
def run_migrations_offline():
    url = DATABASE_URL
    if not url:
        raise RuntimeError("❌ DATABASE_URL introuvable pour migrations offline.")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
        compare_server_default=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

# ============================================================
# 🚀 MIGRATIONS ONLINE
# ============================================================
def run_migrations_online():
    connectable = engine

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
            render_as_batch=False,
        )

        with context.begin_transaction():
            context.run_migrations()

# ============================================================
# 🔄 Lancement
# ============================================================
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
