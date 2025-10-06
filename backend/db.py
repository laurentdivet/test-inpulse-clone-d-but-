#!/usr/bin/env python3
"""
===============================================================
📦 Module : backend/db.py
---------------------------------------------------------------
Connexion MySQL via SQLAlchemy + gestion robuste de l'environnement.
Chargement automatique du fichier .env (backend/ ou racine).
Vérifie automatiquement la connexion à la base au démarrage.
Compatible développement, tests et production.
===============================================================
"""

import os
import urllib.parse
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv


# =========================================================
# 🔹 Chargement des variables d’environnement
# =========================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, os.pardir))
ENV_BACKEND = os.path.join(BASE_DIR, ".env")
ENV_ROOT = os.path.join(ROOT_DIR, ".env")

if os.path.exists(ENV_BACKEND):
    load_dotenv(ENV_BACKEND)
    env_source = ENV_BACKEND
elif os.path.exists(ENV_ROOT):
    load_dotenv(ENV_ROOT)
    env_source = ENV_ROOT
else:
    env_source = None
    print("⚠️  Aucun fichier .env trouvé (backend/ ou racine). "
          "Les variables système seront utilisées.")

if env_source:
    print(f"🔎 Variables d’environnement chargées depuis : {env_source}")

# =========================================================
# 🔹 Lecture et validation des variables
# =========================================================
DB_USER = os.getenv("DB_USER", "inpulse_user").strip()
DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!").strip()
DB_HOST = os.getenv("DB_HOST", "127.0.0.1").strip()
DB_PORT = os.getenv("DB_PORT", "3306").strip()
DB_NAME = os.getenv("DB_NAME", "inpulse").strip()
DEBUG = os.getenv("DEBUG", "false").lower() in ("1", "true", "yes")

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://inpulse_user:SuperMotDePasseAI2025!@127.0.0.1:3306/inpulse").strip()


# =========================================================
# 🔹 Construction automatique du DATABASE_URL si absent
# =========================================================
if not DATABASE_URL:
    if DB_USER and DB_NAME:
        safe_password = urllib.parse.quote_plus(DB_PASSWORD)
        DATABASE_URL = f"mysql+pymysql://{DB_USER}:{safe_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    else:
        print("⚠️  Variables MySQL incomplètes — fallback en SQLite (mode test).")
        DATABASE_URL = "sqlite+pysqlite:///:memory:"

if not DATABASE_URL:
    raise ValueError(
        "❌ Impossible de déterminer DATABASE_URL.\n"
        "➡️ Vérifie ton .env ou ta configuration MySQL."
    )

# =========================================================
# 🔹 Création du moteur SQLAlchemy
# =========================================================
try:
    engine = create_engine(
        DATABASE_URL,
        echo=DEBUG,                # Active les logs SQL si DEBUG=true
        pool_pre_ping=True,        # Vérifie les connexions cassées
        pool_recycle=3600,         # Recycle toutes les heures (MySQL best practice)
        pool_size=10,              # Taille du pool
        max_overflow=20,           # Connexions temporaires max
        future=True,               # API SQLAlchemy 2.x
    )
except Exception as e:
    raise RuntimeError(f"❌ Erreur lors de la création du moteur SQLAlchemy : {e}")

# =========================================================
# 🔹 Vérification automatique de la connexion
# =========================================================
try:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
        print(f"✅ Connexion à la base établie avec succès : {DATABASE_URL}")
except Exception as e:
    print(f"❌ Échec de connexion à la base ({DATABASE_URL}) : {e}")
    print("➡️ Vérifie que MySQL est démarré et que ton .env contient :")
    print("   DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME")
    raise SystemExit(1)

# =========================================================
# 🔹 Session & Base ORM
# =========================================================
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    future=True,
)
Base = declarative_base()

# =========================================================
# 🔹 Dépendance standard pour FastAPI
# =========================================================
def get_db():
    """
    Fournit une session SQLAlchemy pour les routes FastAPI.

    Exemple :
        @router.get("/items")
        def list_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# =========================================================
# 🔹 Mode exécution directe (debug / init)
# =========================================================
if __name__ == "__main__":
    print("🔧 Initialisation de la base de données...")
    try:
        # Import différé pour éviter les boucles circulaires
        from backend import models  
        Base.metadata.create_all(bind=engine)
        print(f"✅ Base initialisée avec succès sur : {DATABASE_URL}")
    except Exception as e:
        print(f"❌ Erreur d’initialisation de la base : {e}")
