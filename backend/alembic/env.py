from logging.config import fileConfig
import os, sys

from alembic import context
from sqlalchemy import engine_from_config, pool

# --- Import projet ---
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(BASE_DIR)

from db import Base

# Imports explicites des modèles pour qu'Alembic les détecte
import models.suppliers
import models.supplier_orders
import models.supplier_items
import models.purchase
import models.inventory
import models.menu_item
import models.customer
import models.order_items
import models.orders
import models.ingredients
import models.recipes
import models.recipe_ingredients  # ⚡ à ne pas oublier si tu l’as

# --- Configuration Alembic ---
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# C’est ce que Alembic utilise pour comparer modèles <-> BDD
target_metadata = Base.metadata


def run_migrations_offline():
    """Exécuter les migrations en mode 'offline'."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Exécuter les migrations en mode 'online'."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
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
