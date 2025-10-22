#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================
# ✅ backend/tests/conftest.py
# Configuration PyTest + SQLAlchemy (base unique 'inpulse')
# ------------------------------------------------------------
# - Les tests utilisent directement la base MySQL 'inpulse'
# - Chaque test s'exécute dans une transaction rollbackée
# - Aucune donnée réelle n'est modifiée de façon permanente
# ============================================================

import os
import sys
import pytest
from sqlalchemy import text
from dotenv import load_dotenv

# --- Ajout du dossier backend au PYTHONPATH ---
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

# Import des éléments centraux SQLAlchemy
from db import engine, SessionLocal, Base, check_connection  # depuis backend/db.py


# ============================================================
# Chargement de l'environnement et vérification de la base
# ============================================================

load_dotenv()

DB_NAME = os.getenv("DB_NAME", "inpulse")
if DB_NAME != "inpulse":
    raise RuntimeError(
        f"❌ Mauvaise configuration: DB_NAME='{DB_NAME}'. "
        "Les tests ne peuvent tourner que sur la base unique 'inpulse'."
    )

# Vérifie la connexion MySQL au démarrage
@pytest.fixture(scope="session", autouse=True)
def verify_db_connection():
    """Vérifie que la base MySQL 'inpulse' est accessible avant les tests."""
    check_connection()


# ============================================================
# Fixtures PyTest : sessions rollback-safe
# ============================================================

@pytest.fixture(scope="function")
def db_session():
    """
    Fournit une session SQLAlchemy isolée :
    - crée une transaction au début du test
    - rollback automatique à la fin
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = SessionLocal(bind=connection)

    yield session  # le test s'exécute ici

    # Rollback et nettoyage
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def db():
    """Alias pour db_session pour compatibilité avec les anciens tests."""
    connection = engine.connect()
    transaction = connection.begin()
    session = SessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def db_engine():
    """Fournit l'engine SQLAlchemy pour les tests qui en ont besoin."""
    yield engine


# ============================================================
# Helpers optionnels
# ============================================================

@pytest.fixture(scope="function")
def truncate_table(db_session):
    """
    Helper pour vider une table temporairement pendant un test.
    Exemple :
        truncate_table('sales_forecasts')
    """
    def _truncate(table_name: str):
        db_session.execute(text(f"DELETE FROM {table_name}"))
        db_session.commit()
    return _truncate
