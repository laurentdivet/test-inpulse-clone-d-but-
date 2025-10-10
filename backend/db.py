#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================
📦 Module : backend/db.py
---------------------------------------------------------------
Connexion MySQL via SQLAlchemy + gestion robuste de l'environnement.
===============================================================
"""

import os
import sys
import urllib.parse
import importlib
import pkgutil
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from dotenv import load_dotenv

# ============================================================
# 🧱 Chemins et environnement
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))            # backend/
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))     # racine projet

# 🔧 Ajoute backend/ au PYTHONPATH si absent
if BASE_DIR not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
    sys.path.insert(0, BASE_DIR)

ENV_BACKEND = os.path.join(BASE_DIR, ".env")
ENV_ROOT = os.path.join(PROJECT_ROOT, ".env")

env_source = None
if os.path.exists(ENV_BACKEND):
    load_dotenv(ENV_BACKEND, override=True)
    env_source = ENV_BACKEND
elif os.path.exists(ENV_ROOT):
    load_dotenv(ENV_ROOT, override=True)
    env_source = ENV_ROOT

if env_source:
    print(f"🔎 Variables d’environnement chargées depuis : {env_source}")
else:
    print("⚠️ Aucun fichier .env trouvé — les variables système seront utilisées.")

# ============================================================
# 🧩 Configuration MySQL
# ============================================================
DB_USER = os.getenv("DB_USER", "inpulse").strip()
DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!").strip()
DB_HOST = os.getenv("DB_HOST", "db").strip()
DB_PORT = os.getenv("DB_PORT", "3306").strip()
DB_NAME = os.getenv("DB_NAME", "inpulse").strip()
DEBUG = os.getenv("DEBUG", "false").lower() in ("1", "true", "yes")

# Encodage sûr du mot de passe
safe_password = urllib.parse.quote_plus(DB_PASSWORD)

# URL complète SQLAlchemy
SQLALCHEMY_DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{safe_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# ============================================================
# 🧱 Base ORM commune
# ============================================================
Base = declarative_base()

# ============================================================
# ⚙️ Création du moteur SQLAlchemy
# ============================================================
try:
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        echo=DEBUG,
        pool_pre_ping=True,
        pool_recycle=3600,
        pool_size=10,
        max_overflow=20,
        future=True,
    )
except Exception as e:
    raise RuntimeError(f"❌ Erreur de création du moteur SQLAlchemy : {e}")

# ============================================================
# 🔍 Vérification de la connexion
# ============================================================
try:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
        print(f"✅ Connexion à la base établie avec succès : {SQLALCHEMY_DATABASE_URL}")
except Exception as e:
    print(f"❌ Échec de connexion à la base ({SQLALCHEMY_DATABASE_URL}) : {e}")
    raise SystemExit(1)

# ============================================================
# 🧩 Session SQLAlchemy
# ============================================================
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    future=True,
)

def get_db() -> Session:
    """Session SQLAlchemy pour FastAPI ou scripts."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ============================================================
# 🧪 Initialisation complète du schéma
# ============================================================
if __name__ == "__main__":
    print("🔧 Initialisation du schéma de la base...")
    try:
        import backend.models
        for _, module_name, _ in pkgutil.iter_modules(backend.models.__path__):
            importlib.import_module(f"backend.models.{module_name}")

        Base.metadata.create_all(bind=engine)
        print(f"✅ Base initialisée avec succès sur : {SQLALCHEMY_DATABASE_URL}")
    except Exception as e:
        print(f"💥 Erreur d’initialisation de la base : {e}")
