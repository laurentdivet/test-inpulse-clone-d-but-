#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
⚙️ Configuration Environnement – Délice’Go v13.4 Stable ✅
------------------------------------------------------------
Charge les variables d'environnement (.env) et gère les
connexions DB fallback (local / Docker).
============================================================
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def load_env(env_path: str = ".env") -> None:
    """Charge le fichier .env si présent."""
    if os.path.exists(env_path):
        load_dotenv(env_path)
        print(f"🔎 Variables d’environnement chargées depuis : {os.path.abspath(env_path)}")
    else:
        print("⚠️ Fichier .env introuvable, variables non chargées.")


def get_database_url() -> str:
    """Retourne l’URL de connexion MySQL avec fallback localhost."""
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("⚠️ DATABASE_URL manquant, fallback sur localhost.")
        db_user = os.getenv("DB_USER", "inpulse")
        db_pass = os.getenv("DB_PASSWORD", "")
        db_host = os.getenv("DB_HOST", "127.0.0.1")
        db_port = os.getenv("DB_PORT", "3306")
        db_name = os.getenv("DB_NAME", "inpulse")
        db_url = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    return db_url


# ============================================================
# 🧩 Initialisation SQLAlchemy
# ============================================================
load_env()
DATABASE_URL = get_database_url()

try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    print(f"✅ Connexion à la base réussie : {DATABASE_URL.split('@')[-1]}")
except Exception as e:
    print(f"❌ Erreur de connexion à la base : {e}")
    SessionLocal = None
