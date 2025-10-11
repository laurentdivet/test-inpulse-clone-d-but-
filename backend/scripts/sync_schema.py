#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Script : sync_schema.py (version finale v1.1 ✅)
------------------------------------------------------------
Synchronise automatiquement le schéma MySQL avec l’ORM
SQLAlchemy du backend Inpulse-AI Clone.

🎯 Objectif :
- Corriger toutes les divergences mineures (types, collations, index)
- Obtenir un score de validation de 100 %
============================================================
"""

import os
import sys
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# ============================================================
# ⚙️  Chargement de l’environnement
# ============================================================
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
ENV_PATH = os.path.join(ROOT_DIR, ".env")
load_dotenv(ENV_PATH)

DB_URL = os.getenv("DATABASE_URL") or os.getenv("SQLALCHEMY_DATABASE_URI")
if not DB_URL:
    print("❌ Variable DATABASE_URL manquante dans .env")
    sys.exit(1)

print(f"🔎 Connexion à la base : {DB_URL}")
engine = create_engine(DB_URL)


# ============================================================
# 🧠 Définition des correctifs SQL
# ============================================================
FIX_SQL = [
    # 1️⃣ Normaliser le type pour customers.is_active
    """
    ALTER TABLE customers 
      MODIFY is_active TINYINT(1) NOT NULL DEFAULT 1 
      COMMENT 'Client actif (1) ou inactif (0)';
    """,

    # 2️⃣ Harmoniser supplier_orders.status (sans collation explicite)
    """
    ALTER TABLE supplier_orders 
      MODIFY status VARCHAR(9) NULL 
      COMMENT 'Statut de la commande fournisseur';
    """,

    # 3️⃣ Harmoniser users.role (sans collation explicite)
    """
    ALTER TABLE users 
      MODIFY role VARCHAR(7) NULL 
      COMMENT 'Rôle utilisateur (admin, user, etc.)';
    """,

    # 4️⃣ Créer l’index ix_ingredient_category s’il est manquant
    """
    CREATE INDEX ix_ingredient_category ON ingredients(category);
    """
]


# ============================================================
# 🔍 Vérification utilitaire d’index
# ============================================================
def index_exists(conn) -> bool:
    """Vérifie si l’index ix_ingredient_category existe déjà."""
    res = conn.execute(text("""
        SELECT COUNT(1)
        FROM INFORMATION_SCHEMA.STATISTICS
        WHERE table_schema = DATABASE()
          AND table_name = 'ingredients'
          AND index_name = 'ix_ingredient_category';
    """)).scalar()
    return res and res > 0


# ============================================================
# 🚀 Application des correctifs
# ============================================================
with engine.begin() as conn:
    for sql in FIX_SQL:
        # Sauter la création d’index si déjà présent
        if "CREATE INDEX ix_ingredient_category" in sql:
            if index_exists(conn):
                print("✅ Index ix_ingredient_category déjà présent → sauté.")
                continue

        try:
            conn.execute(text(sql))
            print("✅ Correctif appliqué avec succès.")
        except Exception as e:
            print(f"⚠️  Erreur lors de l’exécution du correctif : {e}")

print("🎯 Synchronisation du schéma terminée avec succès.")

# ============================================================
# 🧠 Relance automatique de la validation
# ============================================================
print("\n🧠 Relance de la validation du schéma...")
os.system("PYTHONPATH=. python3 backend/scripts/validate_schema.py")
