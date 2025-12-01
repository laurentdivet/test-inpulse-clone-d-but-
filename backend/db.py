#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================
📦 Module : backend/db.py (v14.7 Stable — ORM + Tests + Alembic)
---------------------------------------------------------------
Point d’entrée unique pour SQLAlchemy dans tout le backend.

Compatibilité complète :
 - FastAPI
 - ORM SQLAlchemy 2.x
 - validate_schema.py
 - Alembic autogenerate
 - Tous les tests PyTest (héritage Inpulse-AI Clone)

Inclut les fonctions legacy attendues par les tests :
 - get_engine()
 - get_session()
 - reset_database()

⚠️ Ne charge PAS .env directement (chargé via backend.core.settings)
===============================================================
"""

from __future__ import annotations

import logging

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session

# ⭐ Import correct de settings (selon ta vraie structure)
from backend.core.settings import settings

# ⭐ Import de la Base unique depuis database.py (où tous les modèles l'importent aussi)
from backend.core.database import Base


logger = logging.getLogger(__name__)


# ============================================================
# 🔌 URL finale selon l’environnement
# ============================================================

SQLALCHEMY_DATABASE_URL: str = settings.SQLALCHEMY_DATABASE_URI


# ============================================================
# 🛢️ Engine SQLAlchemy unique
# ============================================================

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=settings.DEBUG,
    future=True,
)


# ============================================================
# 🧱 Base ORM commune (importée depuis backend.core.database)
# ============================================================
# La Base est définie dans backend/core/database.py et importée ci-dessus
# Tous les modèles l'importent depuis le même endroit pour garantir
# qu'il n'y ait qu'une seule instance de Base.metadata


# ============================================================
# 📦 Session locale
# ============================================================

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    future=True,
)


# ============================================================
# 🔌 get_db — dépendance FastAPI
# ============================================================

def get_db():
    """Session dépendance FastAPI."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================================
# 🔹 Fonctions legacy (compat PyTest + Inpulse)
# ============================================================

def get_engine(database: str | None = None):
    """
    Retourne l'engine SQLAlchemy.

    - Si `database` est None (par défaut), retourne l'engine global partagé.
    - Si `database` est une chaîne, construit un engine ad-hoc pointant
      vers la même instance MySQL mais en changeant le nom de base de
      données (utile pour les tests qui isolent leur DB).
    """
    # Cas par défaut : engine partagé
    if database is None:
        return engine

    # Tenter de reconstruire l'URL en remplaçant le nom de base
    try:
        base_url, _ = SQLALCHEMY_DATABASE_URL.rsplit("/", 1)
        new_url = f"{base_url}/{database}"
    except Exception:
        # Si parsing échoue, essayer une construction basique via settings
        new_url = (
            f"mysql+pymysql://{settings.DB_USER}:{settings.DB_PASSWORD}"
            f"@{settings.DB_HOST}:{settings.DB_PORT}/{database}"
        )

    # Créer et retourner un engine non-global (l'appelant gère sa durée de vie)
    return create_engine(
        new_url,
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=settings.DEBUG,
        future=True,
    )


def get_session() -> Session:
    return SessionLocal()


def reset_database():
    """
    Réinitialise complètement le schéma.
    Utilisé par de nombreux tests pipeline end-to-end.
    """
    logger.warning("⚠️ Réinitialisation complète de la base (tests only).")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def check_connection(timeout: int = 5) -> bool:
    """
    Vérifie la connexion à la base de données en exécutant une simple requête.

    Lance une exception en cas d'échec pour interrompre les tests tôt.
    Retourne True si la connexion est OK.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("✅ Connexion à la base réussie : %s", SQLALCHEMY_DATABASE_URL)
        return True
    except Exception as exc:
        logger.exception("❌ Échec de connexion (%s) : %s", SQLALCHEMY_DATABASE_URL, exc)
        # Remonter l'exception pour que les tests s'arrêtent proprement
        raise


# ============================================================
# 📌 Chargement automatique des modèles ORM
#   ⚠️ Indispensable AVANT Alembic & tests
# ============================================================

try:
    import backend.models  # noqa: F401
except Exception as e:
    logger.error(f"Erreur import modèles : {e}")


# ============================================================
# 🚀 Initialisation manuelle (mode script)
# ============================================================

if __name__ == "__main__":
    print("🔧 Initialisation complète du schéma ORM…")

    try:
        import backend.models  # charge tous les modèles
        Base.metadata.create_all(bind=engine)
        print(f"✅ Schéma ORM créé sur : {SQLALCHEMY_DATABASE_URL}")

    except Exception as e:
        print(f"💥 Erreur lors de l’initialisation : {e}")
