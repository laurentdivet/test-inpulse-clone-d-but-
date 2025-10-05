# backend/tests/conftest.py
import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# === Charger le .env ===
load_dotenv()

# --- Définir la chaîne de connexion ---
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse_test")

# Si aucune variable d'env n'est dispo → fallback SQLite pour tests unitaires offline
DB_URL = os.getenv(
    "DB_URL",
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
)

# Pour les tests sans MySQL local, commente la ligne du dessus et décommente celle-ci :
# DB_URL = "sqlite+pysqlite:///:memory:"

# --- Créer moteur et session test ---
engine = create_engine(DB_URL, future=True, echo=False)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture(scope="session")
def db_engine():
    """Renvoie un moteur SQLAlchemy connecté à la base de test."""
    yield engine
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Crée une nouvelle session DB pour chaque test, avec rollback à la fin."""
    from db import Base  # éviter les import circulaires
    Base.metadata.create_all(db_engine)
    connection = db_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session  # le test s’exécute ici

    session.close()
    transaction.rollback()
    connection.close()
    Base.metadata.drop_all(db_engine)
