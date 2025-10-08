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
import sys
import urllib.parse
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from dotenv import load_dotenv

# ============================================================
# 🧩 Corrige le PYTHONPATH
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ============================================================
# ⚙️ Chargement du fichier .env
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

env_source = None
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
    env_source = dotenv_backend
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)
    env_source = dotenv_root

if env_source:
    print(f"📦 Variables d'environnement chargées depuis : {env_source}")
else:
    print("⚠️  Aucun fichier .env trouvé (backend/ ou racine). "
          "Utilisation des variables système.\n")

# ============================================================
# 🔹 Lecture des variables DB
# ============================================================
DB_USER = os.getenv("DB_USER", "inpulse").strip()
DB_PASSWORD = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!").strip()
DB_HOST = os.getenv("DB_HOST", "127.0.0.1").strip()
DB_PORT = os.getenv("DB_PORT", "3306").strip()
DB_NAME = os.getenv("DB_NAME", "inpulse").strip()

# Encodage du mot de passe pour éviter les erreurs d’URL
safe_password = urllib.parse.quote_plus(DB_PASSWORD)

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{safe_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ============================================================
# 🧾 Affichage des infos DB
# ============================================================
print("🔗 Test de connexion MySQL")
print("──────────────────────────────")
print(f"👤 Utilisateur : {DB_USER}")
print(f"🗄️  Base        : {DB_NAME}")
print(f"🌐 Hôte         : {DB_HOST}:{DB_PORT}")
print(f"🔒 Mot de passe : {'*' * len(DB_PASSWORD)}")
print(f"🧩 URL          : {DATABASE_URL}")
print("──────────────────────────────")

# ============================================================
# 🧪 Test de connexion SQLAlchemy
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
        print(f"✅ Connexion réussie à la base de données : résultat SQL → {result}")

    # Optionnel : test du schéma actif
    with engine.connect() as conn:
        db_name = conn.execute(text("SELECT DATABASE();")).scalar()
        print(f"📂 Base active : {db_name}")

except OperationalError as e:
    print(f"❌ Erreur de connexion MySQL : {e.orig}")
    print("💡 Vérifie que le service MySQL tourne et que le mot de passe est correct.")
except SQLAlchemyError as e:
    print(f"❌ Erreur SQLAlchemy : {e}")
except Exception as e:
    print(f"💥 Erreur inattendue : {e}")

# ============================================================
# ✅ Fallback (utile en mode test ou CI/CD)
# ============================================================
if os.getenv("USE_SQLITE_FALLBACK", "false").lower() == "true":
    print("\n🔁 Passage en mode SQLite mémoire pour test...")
    try:
        sqlite_url = "sqlite+pysqlite:///:memory:"
        engine = create_engine(sqlite_url, future=True)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT sqlite_version();")).scalar()
            print(f"✅ Connexion SQLite OK (version {result})")
    except Exception as e:
        print(f"❌ Fallback SQLite échoué : {e}")
