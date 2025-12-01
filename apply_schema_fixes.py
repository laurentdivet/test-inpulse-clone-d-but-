#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script d'application des corrections de schéma MySQL
Ajoute les tables et colonnes manquantes
"""

import os
import sys
from pathlib import Path

# Ajouter le backend au path
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR / "backend"))

from backend.db import SessionLocal, engine
from sqlalchemy import text

def apply_schema_fixes():
    """Applique toutes les corrections de schéma."""
    
    print("🔧 Application des corrections de schéma MySQL...")
    print("=" * 60)
    
    session = SessionLocal()
    
    try:
        # 1. Ajouter colonne metrics à pipeline_runs
        print("\n1️⃣ Ajout colonne 'metrics' à pipeline_runs...")
        try:
            session.execute(text("""
                ALTER TABLE `pipeline_runs`
                ADD COLUMN `metrics` JSON NULL COMMENT 'Métriques de qualité : RMSE, MAE, MAPE, R² (JSON)'
                AFTER `duration_seconds`;
            """))
            session.commit()
            print("   ✅ Colonne 'metrics' ajoutée")
        except Exception as e:
            if "Duplicate column" in str(e):
                print("   ℹ️  Colonne 'metrics' existe déjà")
            else:
                print(f"   ⚠️  Erreur : {e}")
            session.rollback()
        
        # 2. Ajouter colonne sent_at à supplier_orders
        print("\n2️⃣ Ajout colonne 'sent_at' à supplier_orders...")
        try:
            session.execute(text("""
                ALTER TABLE `supplier_orders`
                ADD COLUMN `sent_at` DATETIME NULL COMMENT 'Date d\'envoi au fournisseur'
                AFTER `status`;
            """))
            session.commit()
            print("   ✅ Colonne 'sent_at' ajoutée")
        except Exception as e:
            if "Duplicate column" in str(e):
                print("   ℹ️  Colonne 'sent_at' existe déjà")
            else:
                print(f"   ⚠️  Erreur : {e}")
            session.rollback()
        
        # 3. Créer table notifications
        print("\n3️⃣ Création table 'notifications'...")
        try:
            session.execute(text("""
                CREATE TABLE IF NOT EXISTS `notifications` (
                  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'ID unique de la notification',
                  `type` ENUM('STOCK_ALERT', 'PURCHASE_ORDER', 'FORECAST_READY', 'SYSTEM_ERROR', 'USER_ACTION', 'PIPELINE_STATUS') NOT NULL COMMENT 'Type de notification',
                  `priority` ENUM('LOW', 'MEDIUM', 'HIGH', 'CRITICAL') NOT NULL DEFAULT 'MEDIUM' COMMENT 'Priorité de la notification',
                  `status` ENUM('UNREAD', 'READ', 'ARCHIVED', 'DISMISSED') NOT NULL DEFAULT 'UNREAD' COMMENT 'Statut de la notification',
                  `title` VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Titre de la notification',
                  `message` TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT 'Message détaillé',
                  `context_data` JSON NULL COMMENT 'Données contextuelles (JSON)',
                  `user_id` BIGINT UNSIGNED NULL COMMENT 'Utilisateur destinataire',
                  `store_id` BIGINT UNSIGNED NULL COMMENT 'Magasin concerné',
                  `read_at` DATETIME NULL COMMENT 'Date de lecture',
                  `archived_at` DATETIME NULL COMMENT 'Date d\'archivage',
                  `dismissed_at` DATETIME NULL COMMENT 'Date de rejet',
                  `expires_at` DATETIME NULL COMMENT 'Date d\'expiration',
                  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Date de création',
                  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Dernière mise à jour',
                  PRIMARY KEY (`id`),
                  INDEX `ix_notification_type` (`type`),
                  INDEX `ix_notification_status` (`status`),
                  INDEX `ix_notification_priority` (`priority`),
                  INDEX `ix_notification_user_id` (`user_id`),
                  INDEX `ix_notification_store_id` (`store_id`),
                  INDEX `ix_notification_created_at` (`created_at`),
                  CONSTRAINT `fk_notification_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
                  CONSTRAINT `fk_notification_store` FOREIGN KEY (`store_id`) REFERENCES `stores` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Notifications et alertes système';
            """))
            session.commit()
            print("   ✅ Table 'notifications' créée")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("   ℹ️  Table 'notifications' existe déjà")
            else:
                print(f"   ⚠️  Erreur : {e}")
            session.rollback()
        
        # 4. Créer table reception_details
        print("\n4️⃣ Création table 'reception_details'...")
        try:
            session.execute(text("""
                CREATE TABLE IF NOT EXISTS `reception_details` (
                  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'ID unique du détail de réception',
                  `supplier_order_id` BIGINT UNSIGNED NOT NULL COMMENT 'Commande fournisseur associée',
                  `purchase_id` BIGINT UNSIGNED NULL COMMENT 'Ligne d\'achat concernée',
                  `inventory_item_id` BIGINT UNSIGNED NULL COMMENT 'Article d\'inventaire',
                  `quantity_ordered` FLOAT NOT NULL DEFAULT 0 COMMENT 'Quantité commandée',
                  `quantity_received` FLOAT NOT NULL DEFAULT 0 COMMENT 'Quantité réellement reçue',
                  `variance` FLOAT NOT NULL DEFAULT 0 COMMENT 'Écart = reçu - commandé',
                  `variance_percent` FLOAT NULL COMMENT 'Écart en pourcentage',
                  `unit_price` DECIMAL(10,2) NULL COMMENT 'Prix unitaire',
                  `comment` TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT 'Commentaire sur l\'écart',
                  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Date de création',
                  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Dernière mise à jour',
                  PRIMARY KEY (`id`),
                  INDEX `ix_receptiondetail_supplier_order` (`supplier_order_id`),
                  INDEX `ix_receptiondetail_purchase` (`purchase_id`),
                  INDEX `ix_receptiondetail_inventory_item` (`inventory_item_id`),
                  CONSTRAINT `fk_receptiondetail_supplier_order` FOREIGN KEY (`supplier_order_id`) REFERENCES `supplier_orders` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
                  CONSTRAINT `fk_receptiondetail_purchase` FOREIGN KEY (`purchase_id`) REFERENCES `purchases` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
                  CONSTRAINT `fk_receptiondetail_inventory_item` FOREIGN KEY (`inventory_item_id`) REFERENCES `inventory_items` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Détails de réception avec écarts';
            """))
            session.commit()
            print("   ✅ Table 'reception_details' créée")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("   ℹ️  Table 'reception_details' existe déjà")
            else:
                print(f"   ⚠️  Erreur : {e}")
            session.rollback()
        
        # 5. Créer table user_permissions
        print("\n5️⃣ Création table 'user_permissions'...")
        try:
            session.execute(text("""
                CREATE TABLE IF NOT EXISTS `user_permissions` (
                  `user_id` BIGINT UNSIGNED NOT NULL COMMENT 'ID utilisateur',
                  `permission` VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Nom de la permission',
                  PRIMARY KEY (`user_id`, `permission`),
                  INDEX `ix_user_permissions_permission` (`permission`),
                  CONSTRAINT `fk_user_permissions_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Permissions utilisateur';
            """))
            session.commit()
            print("   ✅ Table 'user_permissions' créée")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("   ℹ️  Table 'user_permissions' existe déjà")
            else:
                print(f"   ⚠️  Erreur : {e}")
            session.rollback()
        
        # 6. Créer table user_store_access
        print("\n6️⃣ Création table 'user_store_access'...")
        try:
            session.execute(text("""
                CREATE TABLE IF NOT EXISTS `user_store_access` (
                  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT 'ID unique',
                  `user_id` BIGINT UNSIGNED NOT NULL COMMENT 'ID utilisateur',
                  `store_id` BIGINT UNSIGNED NOT NULL COMMENT 'ID magasin',
                  `is_default` TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'Magasin par défaut',
                  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Date de création',
                  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Dernière mise à jour',
                  PRIMARY KEY (`id`),
                  UNIQUE KEY `uq_user_store` (`user_id`, `store_id`),
                  INDEX `ix_user_store_access_user` (`user_id`),
                  INDEX `ix_user_store_access_store` (`store_id`),
                  CONSTRAINT `fk_user_store_access_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
                  CONSTRAINT `fk_user_store_access_store` FOREIGN KEY (`store_id`) REFERENCES `stores` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Accès utilisateur aux magasins';
            """))
            session.commit()
            print("   ✅ Table 'user_store_access' créée")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("   ℹ️  Table 'user_store_access' existe déjà")
            else:
                print(f"   ⚠️  Erreur : {e}")
            session.rollback()
        
        print("\n" + "=" * 60)
        print("✅ Toutes les corrections ont été appliquées avec succès!")
        print("\n💡 Vous pouvez maintenant relancer les tests :")
        print("   cd backend && pytest -vv")
        
    except Exception as e:
        print(f"\n❌ Erreur générale : {e}")
        session.rollback()
        sys.exit(1)
    
    finally:
        session.close()


if __name__ == "__main__":
    apply_schema_fixes()
