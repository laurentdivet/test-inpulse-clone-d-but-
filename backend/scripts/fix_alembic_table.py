#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Script : fix_alembic_table.py
------------------------------------------------------------
Vérifie et corrige la table `alembic_version` si nécessaire.

➡ Objectif :
   - Détecter si la colonne `version_num` est trop courte (VARCHAR(32))
   - L’étendre à VARCHAR(64) pour supporter les révisions longues

💡 À exécuter avant un `alembic upgrade head` si des erreurs
   "Data too long for column 'version_num'" apparaissent.
============================================================
"""

import os
import sys
import pymysql
from dotenv import load_dotenv

# === Chargement de l’environnement ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, "..", ".env")
if os.path.exists(ENV_PATH):
    load_dotenv(ENV_PATH)

DB_USER = os.getenv("DB_USER", "inpulse")
DB_PASS = os.getenv("DB_PASSWORD", "SuperMotDePasseAI2025!")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_NAME = os.getenv("DB_NAME", "inpulse")
DB_PORT = int(os.getenv("DB_PORT", 3306))

# === Connexion MySQL ===
try:
    conn = pymysql.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME, port=DB_PORT
    )
    print(f"✅ Connexion MySQL réussie à {DB_HOST}:{DB_PORT}/{DB_NAME}")
except Exception as e:
    print(f"❌ Erreur de connexion MySQL : {e}")
    sys.exit(1)

# === Vérification de la table alembic_version ===
try:
    with conn.cursor() as cursor:
        cursor.execute("SHOW COLUMNS FROM alembic_version LIKE 'version_num';")
        result = cursor.fetchone()
        if not result:
            print("⚠️  Table 'alembic_version' introuvable, rien à corriger.")
        else:
            col_type = result[1]
            print(f"🔍 Type actuel de version_num : {col_type}")
            if "varchar(32" in col_type.lower():
                print("🛠️  Mise à jour du champ version_num → VARCHAR(64)...")
                cursor.execute("ALTER TABLE alembic_version MODIFY version_num VARCHAR(64) NOT NULL;")
                conn.commit()
                print("✅ Colonne version_num mise à jour avec succès (VARCHAR(64)).")
            else:
                print("✅ Aucun changement nécessaire : taille déjà suffisante.")
except Exception as e:
    print(f"❌ Erreur durant la vérification : {e}")
finally:
    conn.close()

print("🏁 Vérification terminée.")
