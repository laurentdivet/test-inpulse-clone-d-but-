#!/usr/bin/env python3
"""
Script de correction finale pour les problèmes persistants.
Corrige :
- Table notifications manquante
- Colonnes pipeline_runs.metrics et supplier_orders.sent_at
- Arguments invalides dans les tests
"""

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

def fix_database_schema():
    """Corrige le schéma de la base de données MySQL."""
    print("\n🔧 Correction du schéma de la base de données...")
    
    with engine.begin() as conn:
        # 1. Ajouter metrics à pipeline_runs
        try:
            conn.execute(text("""
                ALTER TABLE `pipeline_runs`
                ADD COLUMN `metrics` JSON NULL COMMENT 'Métriques de qualité'
            """))
            print("✅ Colonne pipeline_runs.metrics ajoutée")
        except Exception as e:
            if "Duplicate column" in str(e):
                print("⏭️  Colonne pipeline_runs.metrics déjà existante")
            else:
                print(f"❌ Erreur pipeline_runs.metrics: {e}")
        
        # 2. Ajouter sent_at à supplier_orders
        try:
            conn.execute(text("""
                ALTER TABLE `supplier_orders`
                ADD COLUMN `sent_at` DATETIME NULL COMMENT 'Date envoi fournisseur'
            """))
            print("✅ Colonne supplier_orders.sent_at ajoutée")
        except Exception as e:
            if "Duplicate column" in str(e):
                print("⏭️  Colonne supplier_orders.sent_at déjà existante")
            else:
                print(f"❌ Erreur supplier_orders.sent_at: {e}")
        
        # 3. Créer la table notifications (sans ENUM pour éviter les problèmes)
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS `notifications` (
                  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                  `type` VARCHAR(50) NOT NULL,
                  `priority` VARCHAR(20) NOT NULL DEFAULT 'MEDIUM',
                  `status` VARCHAR(20) NOT NULL DEFAULT 'UNREAD',
                  `title` VARCHAR(255) NOT NULL,
                  `message` TEXT NULL,
                  `context_data` JSON NULL,
                  `user_id` BIGINT UNSIGNED NULL,
                  `store_id` BIGINT UNSIGNED NULL,
                  `read_at` DATETIME NULL,
                  `archived_at` DATETIME NULL,
                  `dismissed_at` DATETIME NULL,
                  `expires_at` DATETIME NULL,
                  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                  PRIMARY KEY (`id`),
                  INDEX `ix_notification_type` (`type`),
                  INDEX `ix_notification_status` (`status`),
                  INDEX `ix_notification_user_id` (`user_id`),
                  INDEX `ix_notification_store_id` (`store_id`),
                  CONSTRAINT `fk_notification_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL,
                  CONSTRAINT `fk_notification_store` FOREIGN KEY (`store_id`) REFERENCES `stores` (`id`) ON DELETE SET NULL
                ) ENGINE=InnoDB
            """))
            print("✅ Table notifications créée")
        except Exception as e:
            if "already exists" in str(e):
                print("⏭️  Table notifications déjà existante")
            else:
                print(f"❌ Erreur notifications: {e}")

def fix_test_files():
    """Corrige les arguments invalides dans les fichiers de test."""
    print("\n🔧 Correction des fichiers de test...")
    
    replacements = [
        # Correction 1: reference → source, notes → comment
        {
            "file": "backend/tests/test_phase1_endpoints.py",
            "old": 'reference=',
            "new": 'source=',
            "description": "StockMovement: reference → source"
        },
        {
            "file": "backend/tests/test_phase1_endpoints.py",
            "old": 'notes=',
            "new": 'comment=',
            "description": "StockMovement: notes → comment"
        },
        # Correction 2: total_cost → total_amount
        {
            "file": "backend/tests/test_phase2_endpoints.py",
            "old": 'total_cost=',
            "new": 'total_amount=',
            "description": "SupplierOrder: total_cost → total_amount"
        },
        # Correction 3: ingredient_id → inventory_item_id
        {
            "file": "backend/tests/test_phase2_endpoints.py",
            "old": 'ingredient_id=',
            "new": 'inventory_item_id=',
            "description": "SupplierItem: ingredient_id → inventory_item_id"
        }
    ]
    
    for repl in replacements:
        try:
            file_path = Path(repl["file"])
            if file_path.exists():
                content = file_path.read_text()
                if repl["old"] in content:
                    new_content = content.replace(repl["old"], repl["new"])
                    file_path.write_text(new_content)
                    count = content.count(repl["old"])
                    print(f"✅ {repl['description']} ({count} occurrences)")
                else:
                    print(f"⏭️  {repl['description']} - déjà corrigé")
            else:
                print(f"⚠️  Fichier introuvable: {file_path}")
        except Exception as e:
            print(f"❌ Erreur {repl['file']}: {e}")

def main():
    print("=" * 60)
    print("🚀 CORRECTION FINALE DES PROBLÈMES PERSISTANTS")
    print("=" * 60)
    
    try:
        # Étape 1: Correction base de données
        fix_database_schema()
        
        # Étape 2: Correction fichiers de test
        fix_test_files()
        
        print("\n" + "=" * 60)
        print("✅ CORRECTIONS TERMINÉES")
        print("=" * 60)
        print("\n📋 Étapes suivantes:")
        print("1. Relancer les tests: cd backend && pytest -vv tests/ --tb=short")
        print("2. Vérifier les résultats")
        
    except Exception as e:
        print(f"\n❌ ERREUR CRITIQUE: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
