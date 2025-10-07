#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===============================================================
📦 Module : backend/db.py
---------------------------------------------------------------
Connexion MySQL via SQLAlchemy + gestion robuste de l'environnement.
- Charge automatiquement le bon fichier .env (priorité backend/.env)
- Vérifie la connexion à la base au démarrage
- Fournit une session unique (SessionLocal)
- Déclare une seule instance de Base pour tous les modèles ORM
===============================================================
"""

import os
import sys
import urllib.parse
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from dotenv import load_dotenv

# ============================================================
# 🧱 Préparation et import environnement
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))           # backend/
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))    # racine projet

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
    print("⚠️  Aucun fichier .env trouvé — les variables système seront utilisées.")

# ============================================================
# 🧩 Configuration de la connexion MySQL
# ============================================================
DB_USER = os.getenv("DB_USER", "inpulse").strip()
DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!").strip()
DB_HOST = os.getenv("DB_HOST", "127.0.0.1").strip()
DB_PORT = os.getenv("DB_PORT", "3306").strip()
DB_NAME = os.getenv("DB_NAME", "inpulse").strip()
DEBUG = os.getenv("DEBUG", "false").lower() in ("1", "true", "yes")

# Encodage sûr du mot de passe
safe_password = urllib.parse.quote_plus(DB_PASSWORD)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"mysql+pymysql://{DB_USER}:{safe_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
).strip()

if not DATABASE_URL:
    raise ValueError(
        "❌ Impossible de déterminer DATABASE_URL.\n"
        "➡️ Vérifie ton .env ou ta configuration MySQL."
    )

# ============================================================
# 🧱 Déclaration de Base (avant tout import modèle)
# ============================================================
Base = declarative_base()  # ✅ Corrige ton erreur "NoneType takes no arguments"

# ============================================================
# ⚙️ Création du moteur SQLAlchemy
# ============================================================
try:
    engine = create_engine(
        DATABASE_URL,
        echo=DEBUG,
        pool_pre_ping=True,
        pool_recycle=3600,
        pool_size=10,
        max_overflow=20,
        future=True,
    )
except Exception as e:
    raise RuntimeError(f"❌ Erreur lors de la création du moteur SQLAlchemy : {e}")

# ============================================================
# 🔍 Vérification de la connexion à la base
# ============================================================
try:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
        print(f"✅ Connexion à la base établie avec succès : {DATABASE_URL}")
except Exception as e:
    print(f"❌ Échec de connexion à la base ({DATABASE_URL}) : {e}")
    print("➡️ Vérifie que MySQL est démarré et que ton .env contient :")
    print("   DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME")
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

# ============================================================
# 🧰 Dépendance standard pour FastAPI / scripts
# ============================================================
def get_db() -> Session:
    """
    Fournit une session SQLAlchemy pour FastAPI ou scripts.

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

# ============================================================
# 🧪 Mode exécution directe (debug / init)
# ============================================================
if __name__ == "__main__":
    print("🔧 Initialisation du schéma de la base...")
    try:
        # Import différé : évite les boucles circulaires
        from backend import models

        Base.metadata.create_all(bind=engine)
        print(f"✅ Base initialisée avec succès sur : {DATABASE_URL}")
    except Exception as e:
        print(f"💥 Erreur d’initialisation de la base : {e}")
