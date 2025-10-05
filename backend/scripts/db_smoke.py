#!/usr/bin/env python3
"""
Petit test de connexion MySQL via SQLAlchemy.
Permet de vérifier que les variables d'environnement DB sont correctes.
"""

import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Charger les variables d'environnement depuis .env
load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

# Construire la chaîne de connexion
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

print(f"🔗 Test de connexion à {DATABASE_URL}")

# Créer un moteur SQLAlchemy
try:
    engine = create_engine(DATABASE_URL, echo=False, future=True)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1")).scalar()
        print(f"✅ Connexion réussie, réponse SQL : {result}")
except Exception as e:
    print(f"❌ Erreur de connexion à la base de données : {e}")
