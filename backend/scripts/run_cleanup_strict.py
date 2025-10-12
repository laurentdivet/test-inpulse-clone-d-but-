#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Script : run_cleanup_strict.py
------------------------------------------------------------
🎯 Exécute le script SQL backend/models/sql/cleanup_schema_strict.sql
pour aligner strictement le schéma MySQL avec le modèle ORM.

Usage :
    PYTHONPATH=. python3 backend/scripts/run_cleanup_strict.py
============================================================
"""

import os
import sys
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

# ============================================================
# ⚙️ Détection du bon chemin projet
# ============================================================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))        # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(CURRENT_DIR, ".."))  # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, "..")) # test_inpulse_clone

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# ============================================================
# 📦 Chargement du .env
# ============================================================
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 🔌 Connexion à la DB via backend.db
# ============================================================
try:
    from backend.db import engine
except Exception as e:
    print(f"❌ Erreur lors de l’import de backend.db : {e}")
    sys.exit(1)

# ============================================================
# 📜 Lecture du fichier SQL
# ============================================================
SQL_FILE = os.path.join(BACKEND_DIR, "models", "sql", "cleanup_schema_strict.sql")

if not os.path.exists(SQL_FILE):
    print(f"❌ Fichier SQL introuvable : {SQL_FILE}")
    sys.exit(1)

with open(SQL_FILE, "r", encoding="utf-8") as f:
    sql_content = f.read()

# Supprime les lignes vides et commentaires
sql_commands = [
    cmd.strip()
    for cmd in sql_content.split(";")
    if cmd.strip() and not cmd.strip().startswith("--")
]

# ============================================================
# 🚀 Exécution
# ============================================================
print("🔧 Exécution du nettoyage strict du schéma...")

with engine.connect() as conn:
    for cmd in sql_commands:
        try:
            conn.execute(text(cmd))
            print(f"✅ {cmd[:100]}...")
        except SQLAlchemyError as e:
            print(f"⚠️  Erreur sur : {cmd[:100]} → {e}")

print("🏁 Nettoyage strict terminé avec succès.")
