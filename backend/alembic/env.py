import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context

# --- Import du projet ---
# On ajoute le chemin parent pour trouver database.py et models/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from database import Base, SQLALCHEMY_DATABASE_URL
from models import Order, OrderItem  # 👈 IMPORTANT pour qu’Alembic les voie

# --- Config Alembic ---
config = context.config

# Écraser sqlalchemy.url avec la vraie URL venant de database.py
config.set_main_option("sqlalchemy.url", SQLALCHEMY_DATABASE_URL)

# Logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# C’est ici qu’Alembic va lire les modèles SQLAlchemy pour autogenerate
target_metadata = Base.metadata


# --- Filtre pour ignorer les vieilles tables inutiles ---
def include_object(object, name, type_, reflected, compare_to):
    if type_ == "table" and (
        name.startswith("osp") or
        name.startswith("ti_") or
        name in ["clients", "menus", "sales_fact", "weather_fact"]  # ⚡ sans "orders"
    ):
        return False
    return True


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_object=include_object,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
