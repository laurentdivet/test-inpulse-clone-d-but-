#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================
# backend/tests/conftest.py
# Configuration PyTest + SQLAlchemy 2.0
# ------------------------------------------------------------
# - Connexion unique à la base 'inpulse'
# - Session isolée par test avec rollback
# - Compatible avec backend.db.py
# ============================================================

import os
import sys
import pytest
from sqlalchemy import text
from dotenv import load_dotenv

# ============================================================
# 🔧 Configuration du PYTHONPATH
# ============================================================

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

# Import SQLAlchemy
from backend.db import engine, SessionLocal, Base, check_connection


# ============================================================
# 🔍 Vérification des variables d’environnement
# ============================================================

load_dotenv()

DB_NAME = os.getenv("DB_NAME", "inpulse")
if DB_NAME != "inpulse":
    raise RuntimeError(
        f"❌ Tests interdits sur DB_NAME='{DB_NAME}'. "
        "La base de test doit être strictement 'inpulse'."
    )


# ============================================================
# 🔗 Vérification connexion MySQL avant démarrage
# ============================================================

@pytest.fixture(scope="session", autouse=True)
def verify_db_connection():
    """Vérifie l'accès à MySQL avant le lancement des tests."""
    check_connection()


# ============================================================
# 🧪 Fixtures SQLAlchemy — isolation complète
# ============================================================

@pytest.fixture(scope="function")
def db_session():
    """
    Fournit une session SQLAlchemy isolée :
    - ouverture connexion → transaction
    - rollback à la fin
    """
    connection = engine.connect()
    trans = connection.begin()

    # SQLAlchemy 2.0 : création session propre
    session = SessionLocal(bind=connection)

    try:
        yield session
    finally:
        session.close()
        trans.rollback()
        connection.close()


@pytest.fixture(scope="function")
def db(db_session):
    """Alias backward-compatible utilisé par certains tests."""
    yield db_session


@pytest.fixture(scope="function")
def db_engine():
    """Expose l'engine SQLAlchemy."""
    yield engine


# ============================================================
# 🧹 Helper : vider une table pendant un test
# ============================================================

@pytest.fixture()
def truncate_table(db_session):
    """
    Exemple :
        truncate_table("sales_forecasts")
    """
    def _truncate(name: str):
        db_session.execute(text(f"DELETE FROM `{name}`"))
        db_session.commit()
    return _truncate
