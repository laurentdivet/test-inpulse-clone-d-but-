#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧹 Script : reset_database.py
------------------------------------------------------------
Supprime et recrée la base MySQL d’après les modèles ORM.

🎯 Objectif :
    - Aligner la base de données avec le schéma SQLAlchemy
    - Nettoyer les anciennes structures obsolètes
    - Préparer un environnement de test ou de dev propre

⚠️ Attention :
    Ce script détruit TOUTES les données existantes !
============================================================
"""

import os
import sys
from sqlalchemy import text
from dotenv import load_dotenv

# === Charger les modules du projet ===
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from backend.db import Base, get_engine  # noqa: E402
from backend.models import *  # noqa: F403, F401


# ============================================================
# ⚙️ 1. Charger les variables d’environnement
# ============================================================
load_dotenv()
DB_NAME = os.getenv("DB_NAME", "inpulse")
DB_USER = os.getenv("DB_USER", "inpulse")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")

print(f"🔎 Reconnexion à MySQL : {DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# ============================================================
# 🧱 2. Création / Suppression de la base
# ============================================================
root_engine = get_engine(database=None)
with root_engine.connect() as conn:
    conn.execute(text(f"DROP DATABASE IF EXISTS {DB_NAME}"))
    conn.execute(
        text(
            f"CREATE DATABASE {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
    )
    print(f"✅ Base recréée : {DB_NAME}")

# ============================================================
# 🏗️ 3. Création des tables ORM
# ============================================================
engine = get_engine(database=DB_NAME)
Base.metadata.create_all(engine)
print("✅ Tables recréées depuis les modèles ORM.")

# ============================================================
# 🧩 4. Vérification finale
# ============================================================
with engine.connect() as conn:
    result = conn.execute(text("SHOW TABLES"))
    tables = [row[0] for row in result]
    print("📋 Tables présentes :", ", ".join(tables))

print("\n🎉 Réinitialisation complète terminée avec succès !")
