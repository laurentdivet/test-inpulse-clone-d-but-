import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool

# --- Import du projet ---
# On ajoute le chemin parent pour trouver db.py et models/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from db import Base, engine  # ⚡ Import depuis db.py

# --- Config Alembic ---
config = context.config

# Logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Metadata : c’est ici qu’Alembic lit les modèles
target_metadata = Base.metadata


# --- Filtre pour ignorer certaines tables ---
def include_object(object, name, type_, reflected, compare_to):
    # Exclure certaines tables héritées ou inutiles
    excluded_tables = [
        "clients", "menus", "sales_fact", "weather_fact"
    ]
    if type_ == "table" and (
        name.startswith("osp")
        or name.startswith("ti_")
        or name in excluded_tables
    ):
        return False
    return True


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_object=include_object,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = str(engine.url)
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_object=include_object,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
