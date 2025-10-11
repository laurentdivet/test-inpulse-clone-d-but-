#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================
📦 Module : backend/db.py
---------------------------------------------------------------
Connexion MySQL robuste via SQLAlchemy, avec fallback automatique :
- Tente d’abord sur l’hôte déclaré (ex: "db" pour Docker)
- Si échec, bascule automatiquement sur "localhost"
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

# 🔧 Ajoute backend/ et racine au PYTHONPATH si absents
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# 🔍 Recherche du fichier .env (backend ou racine)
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

# ============================================================
# ⚙️ Création du moteur SQLAlchemy (avec fallback automatique)
# ============================================================
def create_sqlalchemy_engine(host: str):
    """Crée un moteur SQLAlchemy pour un hôte donné."""
    url = f"mysql+pymysql://{DB_USER}:{safe_password}@{host}:{DB_PORT}/{DB_NAME}"
    return create_engine(
        url,
        echo=DEBUG,
        pool_pre_ping=True,
        pool_recycle=3600,
        pool_size=10,
        max_overflow=20,
        future=True,
    ), url


def test_connection(engine, url: str) -> bool:
    """Teste la connexion au moteur donné."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print(f"✅ Connexion à la base réussie : {url}")
        return True
    except Exception as e:
        print(f"❌ Échec de connexion ({url}) : {e}")
        return False


# Tentative initiale (souvent 'db' en Docker)
engine, SQLALCHEMY_DATABASE_URL = create_sqlalchemy_engine(DB_HOST)

if not test_connection(engine, SQLALCHEMY_DATABASE_URL):
    print("🔁 Tentative de fallback automatique sur localhost...")
    engine, SQLALCHEMY_DATABASE_URL = create_sqlalchemy_engine("localhost")
    if not test_connection(engine, SQLALCHEMY_DATABASE_URL):
        print("💥 Impossible d’établir une connexion MySQL sur aucun hôte ('db' ni 'localhost').")
        raise SystemExit(1)

# ============================================================
# 🧱 Base ORM commune
# ============================================================
Base = declarative_base()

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
