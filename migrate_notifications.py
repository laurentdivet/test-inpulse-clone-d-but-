#!/usr/bin/env python3
"""Migration pour aligner la table notifications avec le modèle ORM."""

import os
import sys
from pathlib import Path

# Charger les variables d'environnement
from dotenv import load_dotenv
load_dotenv()

# Si DATABASE_URL n'est pas défini, utiliser les variables du .env.local
if not os.getenv("DATABASE_URL"):
    os.environ["DATABASE_URL"] = "mysql+pymysql://inpulse:SuperMotDePasseAI2025!@127.0.0.1:3306/inpulse_test"

# Ajouter le répertoire backend au PYTHONPATH
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

from sqlalchemy import text, create_engine

# Créer l'engine directement
engine = create_engine(os.getenv("DATABASE_URL"))

def main():
    print("🔧 Migration de la table notifications...")
    
    with engine.begin() as conn:
        # 1. Supprimer action_url et action_label (sans IF EXISTS car MySQL ne le supporte pas)
        try:
            conn.execute(text("ALTER TABLE `notifications` DROP COLUMN `action_url`"))
            print("✅ Colonne action_url supprimée")
        except Exception as e:
            if "Unknown column" in str(e) or "Can't DROP" in str(e):
                print("⏭️  action_url n'existe pas")
            else:
                print(f"⚠️  action_url: {e}")
        
        try:
            conn.execute(text("ALTER TABLE `notifications` DROP COLUMN `action_label`"))
            print("✅ Colonne action_label supprimée")
        except Exception as e:
            if "Unknown column" in str(e) or "Can't DROP" in str(e):
                print("⏭️  action_label n'existe pas")
            else:
                print(f"⚠️  action_label: {e}")
        
        # 2. Ajouter dismissed_at
        try:
            conn.execute(text("""
                ALTER TABLE `notifications`
                ADD COLUMN `dismissed_at` DATETIME NULL COMMENT 'Date de rejet/ignorance'
                AFTER `archived_at`
            """))
            print("✅ Colonne dismissed_at ajoutée")
        except Exception as e:
            if "Duplicate column" in str(e):
                print("⏭️  dismissed_at existe déjà")
            else:
                print(f"❌ Erreur dismissed_at: {e}")
    
    print("\n✅ Migration terminée !")

if __name__ == "__main__":
    main()
