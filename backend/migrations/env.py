from logging.config import fileConfig

# Imports projet (à adapter si ton db.py et models.py sont dans un package)
from db import Base   # Base = declarative_base()
from models import *  # Import de toutes les classes (Supplier, Purchase, etc.)

from sqlalchemy import engine_from_config, pool
from alembic import context

# --- Alembic configuration ---
config = context.config

# --- Logging configuration ---
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# --- Metadata de ton projet ---
# C’est ici qu’Alembic trouve toutes les tables pour l’autogénération
target_metadata = Base.metadata

# --- Autres options utiles (tu peux en rajouter si besoin plus tard) ---
# Exemple: récupérer des options custom de alembic.ini
# my_important_option = config.get_main_option("my_important_option")


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    Configure le contexte avec juste une URL (pas d’engine).
    Utile pour générer du SQL brut.
    """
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
    """Run migrations in 'online' mode.

    Crée un Engine et attache une connexion pour exécuter directement
    les migrations dans la base.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,        # détecte changements de colonnes
            compare_server_default=True,  # détecte changements de DEFAULT
        )

        with context.begin_transaction():
            context.run_migrat_
