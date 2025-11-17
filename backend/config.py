#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
⚙️ Configuration Environnement – Délice’Go v13.4 Stable ✅
------------------------------------------------------------
Charge les variables d'environnement (.env) et gère les
connexions DB avec fallback automatique (local / Docker).
Compatible avec FastAPI + SQLAlchemy 2.x.
============================================================
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


# ============================================================
# 🌍 Chargement du fichier .env
# ============================================================

def load_env(env_path: str = ".env") -> None:
    """Charge le fichier .env si présent dans le projet."""
    env_file = Path(env_path)
    if env_file.exists():
        load_dotenv(env_file)
        print(f"🔎 Variables d’environnement chargées depuis : {env_file.resolve()}")
    else:
        print("⚠️ Fichier .env introuvable, les variables système seront utilisées.")


# ============================================================
# 🧠 Lecture des variables essentielles
# ============================================================

def get_database_url() -> str:
    """Retourne l’URL de connexion MySQL avec fallback sur localhost."""
    db_url = os.getenv("DATABASE_URL")

    if not db_url:
        print("⚠️ DATABASE_URL manquant → génération d’une URL par défaut.")
        db_user = os.getenv("DB_USER", "inpulse")
        db_pass = os.getenv("DB_PASSWORD", "")
        db_host = os.getenv("DB_HOST", "127.0.0.1")
        db_port = os.getenv("DB_PORT", "3306")
        db_name = os.getenv("DB_NAME", "inpulse")
        db_url = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"

    return db_url


# ============================================================
# 🔐 Paramètres JWT / Application
# ============================================================

class Settings:
    """Paramètres globaux du backend Délice'Go."""

    # JWT & Sécurité
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-dev-secret")  # Harmonisé avec core/config.py
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))  # 24h

    # Environnement
    ENV: str = os.getenv("ENV", "development")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"

    # Base de données
    DATABASE_URL: str = get_database_url()


# Instance globale des paramètres
settings = Settings()


# ============================================================
# 🧩 Initialisation SQLAlchemy
# ============================================================

load_env()
DATABASE_URL = settings.DATABASE_URL

try:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=3600)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    # Sécurise l’affichage du mot de passe
    safe_url = DATABASE_URL.replace(settings.SECRET_KEY, "***") if "@" not in DATABASE_URL else "mysql://***"
    print(f"✅ Connexion à la base réussie : {safe_url}")

except Exception as e:
    print("❌ Erreur de connexion à la base de données :")
    print(f"   {e}")
    SessionLocal = None
    engine = None
