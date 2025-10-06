# ============================================================
# ✅ backend/tests/conftest.py
# Configuration Pytest + SQLAlchemy pour tests isolés
# ============================================================

import os
import sys
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# --- Ajouter le backend au PYTHONPATH ---
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from db import Base  # import centralisé ici

# === Charger les variables d'environnement ===
load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse_test")

# --- Déterminer l’URL de connexion ---
DB_URL = os.getenv(
    "DB_URL",
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
)

# 🔁 Fallback SQLite si la base de test MySQL n’existe pas
if "mysql" not in DB_URL:
    DB_URL = "sqlite+pysqlite:///:memory:"

# --- Initialisation SQLAlchemy ---
engine = create_engine(DB_URL, future=True, echo=False)
TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

# ============================================================
# Fixtures Pytest
# ============================================================

@pytest.fixture(scope="session")
def db_engine():
    """Initialise le moteur pour toute la session de tests."""
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db(db_engine):
    """Session transactionnelle isolée pour chaque test."""
    connection = db_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    try:
        yield session
    finally:
        session.rollback()
        connection.close()
        transaction.rollback()
        session.close()
