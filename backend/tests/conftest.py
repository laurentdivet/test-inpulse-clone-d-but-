# backend/tests/conftest.py
import sys, os
import pytest
from sqlalchemy import text

# S'assurer que la racine backend/ est dans le PYTHONPATH
ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from db import SessionLocal


@pytest.fixture(scope="function")
def db():
    """
    Fixture de connexion DB pour les tests.
    - Crée une session SQLAlchemy
    - Purge la table sales_forecasts avant chaque test
    - Ferme la session après le test
    """
    session = SessionLocal()

    # Nettoyage avant chaque test
    session.execute(text("DELETE FROM sales_forecasts"))
    session.commit()

    yield session

    # Nettoyage après chaque test
    session.execute(text("DELETE FROM sales_forecasts"))
    session.commit()

    session.close()
