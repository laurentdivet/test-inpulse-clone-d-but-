# backend/core/database.py — v15.x STABLE

from __future__ import annotations

import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from backend.core.config import settings

logger = logging.getLogger("backend.database")

# -----------------------
# Base ORM
# -----------------------
Base = declarative_base()

# -----------------------
# Engine
# -----------------------
def _build_engine():
    url = settings.SQLALCHEMY_DATABASE_URI
    return create_engine(
        url,
        echo=False,
        future=True,
        pool_pre_ping=True,
    )

engine = _build_engine()

# -----------------------
# SessionLocal
# -----------------------
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    bind=engine,
)

# -----------------------
# FastAPI dependency
# -----------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------
# Import des modèles SANS planter
# -----------------------
try:
    import backend.models  # noqa
except Exception as e:
    logger.warning(f"Models import skipped: {e}")


# -----------------------
# Test de connexion
# -----------------------
def check_connection(timeout=3):
    try:
        with engine.connect() as conn:
            conn.exec_driver_sql("SELECT 1")
        return True
    except Exception:
        raise
