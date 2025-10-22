#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================
📦 Module : backend/db.py (v10.8.3-stable)
---------------------------------------------------------------
Connexion MySQL robuste via SQLAlchemy, avec fallback automatique :
 - Tente d’abord sur l’hôte déclaré (ex : "db" pour Docker)
 - Si échec, bascule automatiquement sur "localhost"
 - Fournit les utilitaires `check_connection()`, `get_engine()`,
   `init_db()` et `get_db()`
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
    # Ne pas écraser les variables d'environnement existantes (ex: DB_NAME fourni par pytest)
    load_dotenv(ENV_BACKEND, override=False)
    env_source = ENV_BACKEND
elif os.path.exists(ENV_ROOT):
    # Ne pas écraser les variables d'environnement existantes (ex: DB_NAME fourni par pytest)
    load_dotenv(ENV_ROOT, override=False)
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
# ⚙️ Fabrique de moteur SQLAlchemy
# ============================================================
def create_sqlalchemy_engine(host: str, db_name: str):
    """Crée un moteur SQLAlchemy pour un hôte et une base donnés."""
    url = f"mysql+pymysql://{DB_USER}:{safe_password}@{host}:{DB_PORT}/{db_name}"
    return create_engine(
        url,
        echo=DEBUG,
        pool_pre_ping=True,
        pool_recycle=3600,
        pool_size=10,
        max_overflow=20,
        future=True,
    ), url


def check_connection(engine=None, url: str | None = None) -> bool:
    """
    Teste la connexion au moteur fourni (ou à l’actuel),
    renvoie True si la connexion réussit, False sinon.
    """
    eng = engine or globals().get("engine")
    if eng is None:
        return False

    try:
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        if url:
            print(f"✅ Connexion à la base réussie : {url}")
        else:
            print(f"✅ Connexion MySQL établie avec succès ({DB_NAME})")
        return True
    except Exception as e:
        print(f"❌ Échec de connexion ({url or DB_NAME}) : {e}")
        return False


# ============================================================
# 🧩 Fonction publique : get_engine()
# ============================================================
def get_engine(database: str | None = None):
    """
    Retourne un moteur SQLAlchemy pour la base spécifiée.
    Si `database` est None, utilise la base par défaut DB_NAME.
    """
    db_name = database or DB_NAME

    # Tentative initiale (souvent 'db' en Docker)
    engine, url = create_sqlalchemy_engine(DB_HOST, db_name)

    if not check_connection(engine, url):
        print("🔁 Tentative de fallback automatique sur localhost...")
        engine, url = create_sqlalchemy_engine("localhost", db_name)
        if not check_connection(engine, url):
            print("💥 Impossible d’établir une connexion MySQL sur aucun hôte ('db' ni 'localhost').")
            raise SystemExit(1)

    return engine


# ============================================================
# 🧱 Base ORM commune et moteur principal
# ============================================================
Base = declarative_base()
engine = get_engine(DB_NAME)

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
    """Session SQLAlchemy utilisable dans FastAPI ou les scripts."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================================
# 🚀 Initialisation (appelée au démarrage du backend)
# ============================================================
def init_db() -> None:
    """
    Vérifie la connexion et affiche la base active.
    Appelée depuis main.py ou les scripts.
    """
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT DATABASE()")).scalar()
            print(f"✅ Connexion à la base réussie : {DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}")
            print(f"🗃️  Base active : {result}")
    except Exception as e:
        print(f"💥 Erreur lors de l’initialisation de la base : {e}")
        raise


# ============================================================
# 🧪 Initialisation complète du schéma (si exécuté directement)
# ============================================================
if __name__ == "__main__":
    print("🔧 Initialisation complète du schéma ORM...")
    try:
        import backend.models
        for _, module_name, _ in pkgutil.iter_modules(backend.models.__path__):
            importlib.import_module(f"backend.models.{module_name}")

        Base.metadata.create_all(bind=engine)
        print(f"✅ Schéma ORM créé avec succès sur la base : {DB_NAME}")
    except Exception as e:
        print(f"💥 Erreur d’initialisation du schéma : {e}")
