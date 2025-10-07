#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
🔍 Script : test_db_connection.py
--------------------------------------------------------------
Petit utilitaire de test de connexion MySQL via SQLAlchemy.
Permet de vérifier que les variables d'environnement DB sont
correctement chargées (.env racine ou backend/.env).
==============================================================
"""

import os
import urllib.parse
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# ============================================================
# 🔹 Chargement des variables d'environnement (.env)
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_ENV = os.path.join(BASE_DIR, "..", "backend", ".env")
ROOT_ENV = os.path.join(BASE_DIR, "..", ".env")

env_source = None
if os.path.exists(BACKEND_ENV):
    load_dotenv(dotenv_path=BACKEND_ENV, override=True)
    env_source = BACKEND_ENV
elif os.path.exists(ROOT_ENV):
    load_dotenv(dotenv_path=ROOT_ENV, override=True)
    env_source = ROOT_ENV

if env_source:
    print(f"📦 Variables d'environnement chargées depuis : {env_source}")
else:
    print("⚠️  Aucun fichier .env trouvé (backend/ ou racine). "
          "Utilisation des variables système.")

# ============================================================
# 🔹 Lecture des variables DB
# ============================================================
DB_USER = os.getenv("DB_USER", "inpulse").strip()
DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!").strip()
DB_HOST = os.getenv("DB_HOST", "127.0.0.1").strip()
DB_PORT = os.getenv("DB_PORT", "3306").strip()
DB_NAME = os.getenv("DB_NAME", "inpulse").strip()

# Encodage du mot de passe (sécurise les caractères spéciaux)
safe_password = urllib.parse.quote_plus(DB_PASSWORD)

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{safe_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

print("🔗 Test de connexion MySQL")
print("──────────────────────────────")
print(f"👤 Utilisateur : {DB_USER}")
print(f"🗄️  Base        : {DB_NAME}")
print(f"🌐 Hôte         : {DB_HOST}:{DB_PORT}")
print(f"🔒 Mot de passe : {'*' * len(DB_PASSWORD)}")
print(f"🧩 URL          : {DATABASE_URL}")
print("──────────────────────────────")

# ============================================================
# 🔹 Test de connexion SQLAlchemy
# ============================================================
try:
    engine = create_engine(
        DATABASE_URL,
        echo=False,
        pool_pre_ping=True,
        future=True,
    )
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1")).scalar()
        print(f"✅ Connexion réussie, réponse SQL : {result}")
except Exception as e:
    print(f"❌ Erreur de connexion à la base de données : {e}")
