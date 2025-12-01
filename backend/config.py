#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
⚙️ Configuration Environnement – Délice’Go v15.x Stable
------------------------------------------------------------
Charge les variables d'environnement et fournit une interface
unique pour la configuration du backend.
Compatible :
 - FastAPI
 - SQLAlchemy 2.x
 - Alembic
 - Scripts pipeline
============================================================
"""

import os
from pathlib import Path
from dotenv import load_dotenv


# ============================================================
# 🌍 Chargement explicite du .env (si présent)
# ============================================================

def load_env():
    """
    Charge backend/.env ou projet/.env si présent.
    Ne génère aucun print (important pour Alembic).
    """
    backend_env = Path(__file__).resolve().parent / ".env"
    project_env = Path(__file__).resolve().parents[1] / ".env"

    if backend_env.exists():
        load_dotenv(backend_env, override=False)
    elif project_env.exists():
        load_dotenv(project_env, override=False)


# Charger l'environnement avant lecture des settings
load_env()


# ============================================================
# 🔧 Construction propre de DATABASE_URL
# ============================================================

def build_database_url() -> str:
    """
    Priorité totale :
    1️⃣ DATABASE_URL depuis les variables d’environnement (export shell)
    2️⃣ DATABASE_URL du .env
    3️⃣ Fallback local complet
    """

    # 1. ENV SYSTEME (export DATABASE_URL=...)
    env_url = os.getenv("DATABASE_URL")
    if env_url:
        return env_url

    # 2. .env fournit une URL
    env_url_file = os.getenv("DATABASE_URL")
    if env_url_file:
        return env_url_file

    # 3. Fallback localhost (sécurisé)
    user = os.getenv("DB_USER", "inpulse")
    password = os.getenv("DB_PASSWORD", "")
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = os.getenv("DB_PORT", "3306")
    name = os.getenv("DB_NAME", "inpulse")

    return f"mysql+pymysql://{user}:{password}@{host}:{port}/{name}"


# ============================================================
# 🧠 Settings globaux backend
# ============================================================

class Settings:
    """Objet de configuration central."""

    # Sécurité
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-dev-secret")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

    # Environnement
    ENV: str = os.getenv("ENV", "development")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"

    # Base de données
    DATABASE_URL: str = build_database_url()


# Singleton Settings global
settings = Settings()


# ============================================================
# NOTE IMPORTANTE
# Ce module NE crée plus engine / SessionLocal.
# backend/core/database.py est le seul responsable de :
#   - Base
#   - engine
#   - SessionLocal
#
# Cela supprime tous les circular imports.
# ============================================================
