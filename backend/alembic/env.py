import os
import sys
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

# ============================================================
# 📦 Configuration des chemins
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))        # backend/alembic
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))  # backend/
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))  # racine projet

# S'assurer que backend/ est dans le PYTHONPATH
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ============================================================
# ⚙️ Chargement du .env
# ============================================================
from dotenv import load_dotenv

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
    from backend.db import Base, SQLALCHEMY_DATABASE_URL
except Exception as e:
    print(f"❌ Erreur lors de l'import des modèles : {e}")
    Base = None
    SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

# ============================================================
# ⚙️ Configuration Alembic
# ============================================================
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata if Base else None

def run_migrations_offline():
    context.configure(
        url=SQLALCHEMY_DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    connectable = engine_from_config(
        {"sqlalchemy.url": SQLALCHEMY_DATABASE_URL},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
