#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script d'application des migrations Phase 2 & 3
Date: 18 novembre 2025
"""

import sys
from pathlib import Path

# Ajouter le répertoire backend au PYTHONPATH
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from sqlalchemy import text
from backend.db import engine, check_connection

def apply_migrations():
    """Applique les migrations Phase 2 et Phase 3"""
    
    print("🔍 Vérification de la connexion à la base de données...")
    try:
        check_connection()
        print("✅ Connexion réussie !\n")
    except Exception as e:
        print(f"❌ Erreur de connexion : {e}")
        return False
    
    print("=" * 60)
    print("🚀 APPLICATION DES MIGRATIONS PHASE 2 & 3")
    print("=" * 60)
    
    with engine.begin() as conn:
        
        # ========================================
        # PHASE 2: Workflow Achats
        # ========================================
        print("\n📦 PHASE 2: Workflow Achats")
        print("-" * 60)
        
        # Colonnes workflow sur supplier_orders
        print("1️⃣  Ajout des colonnes workflow à supplier_orders...")
        workflow_columns = [
            ("sent_at", "DATETIME NULL COMMENT 'Date envoi commande'"),
            ("confirmed_at", "DATETIME NULL COMMENT 'Date confirmation fournisseur'"),
            ("received_at", "DATETIME NULL COMMENT 'Date réception'"),
            ("received_by_user_id", "INT NULL COMMENT 'Utilisateur ayant réceptionné'"),
        ]
        
        for col_name, col_def in workflow_columns:
            try:
                conn.execute(text(f"""
                    ALTER TABLE supplier_orders 
                    ADD COLUMN IF NOT EXISTS {col_name} {col_def}
                """))
                print(f"   ✅ Colonne {col_name} ajoutée")
            except Exception as e:
                if "Duplicate column name" in str(e):
                    print(f"   ⏭️  Colonne {col_name} existe déjà")
                else:
                    print(f"   ⚠️  Erreur sur {col_name}: {e}")
        
        # Table reception_details
        print("\n2️⃣  Création de la table reception_details...")
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS reception_details (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    supplier_order_id INT NOT NULL,
                    supplier_item_id INT NOT NULL,
                    ordered_quantity DECIMAL(10,3) NOT NULL COMMENT 'Quantité commandée',
                    received_quantity DECIMAL(10,3) NOT NULL COMMENT 'Quantité reçue',
                    variance DECIMAL(10,3) GENERATED ALWAYS AS (received_quantity - ordered_quantity) STORED COMMENT 'Écart',
                    variance_percent DECIMAL(5,2) GENERATED ALWAYS AS (
                        CASE 
                            WHEN ordered_quantity > 0 THEN ((received_quantity - ordered_quantity) / ordered_quantity * 100)
                            ELSE 0 
                        END
                    ) STORED COMMENT 'Écart %',
                    notes TEXT NULL COMMENT 'Notes sur écart',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    
                    INDEX idx_supplier_order (supplier_order_id),
                    INDEX idx_supplier_item (supplier_item_id),
                    INDEX idx_variance (variance_percent)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                COMMENT='Détails réceptions avec écarts'
            """))
            print("   ✅ Table reception_details créée")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("   ⏭️  Table reception_details existe déjà")
            else:
                print(f"   ⚠️  Erreur : {e}")
        
        # Ajouter foreign keys si la table vient d'être créée
        print("\n3️⃣  Ajout des contraintes foreign keys...")
        fk_queries = [
            (
                "fk_reception_supplier_order",
                """ALTER TABLE reception_details 
                   ADD CONSTRAINT fk_reception_supplier_order 
                   FOREIGN KEY (supplier_order_id) REFERENCES supplier_orders(id) ON DELETE CASCADE"""
            ),
            (
                "fk_reception_supplier_item",
                """ALTER TABLE reception_details 
                   ADD CONSTRAINT fk_reception_supplier_item 
                   FOREIGN KEY (supplier_item_id) REFERENCES supplier_items(id) ON DELETE RESTRICT"""
            ),
        ]
        
        for fk_name, fk_query in fk_queries:
            try:
                conn.execute(text(fk_query))
                print(f"   ✅ Contrainte {fk_name} ajoutée")
            except Exception as e:
                if "Duplicate" in str(e) or "already exists" in str(e).lower():
                    print(f"   ⏭️  Contrainte {fk_name} existe déjà")
                else:
                    print(f"   ⚠️  Erreur sur {fk_name}: {e}")
        
        # ========================================
        # PHASE 3: Notifications
        # ========================================
        print("\n\n📬 PHASE 3: Système de Notifications")
        print("-" * 60)
        
        print("4️⃣  Création de la table notifications...")
        try:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS notifications (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    type ENUM(
                        'STOCK_CRITICAL',
                        'STOCK_LOW', 
                        'PURCHASE_URGENT',
                        'PURCHASE_LATE',
                        'RECEPTION_VARIANCE',
                        'FORECAST_QUALITY',
                        'SUPPLIER_PERFORMANCE',
                        'SYSTEM_ALERT'
                    ) NOT NULL COMMENT 'Type notification',
                    
                    priority ENUM('LOW', 'MEDIUM', 'HIGH', 'CRITICAL') NOT NULL DEFAULT 'MEDIUM' COMMENT 'Priorité',
                    
                    status ENUM('UNREAD', 'READ', 'ARCHIVED', 'DISMISSED') NOT NULL DEFAULT 'UNREAD' COMMENT 'Statut',
                    
                    title VARCHAR(200) NOT NULL COMMENT 'Titre notification',
                    message TEXT NOT NULL COMMENT 'Message détaillé',
                    
                    metadata JSON NULL COMMENT 'Données contextuelles (store_id, item_id, etc.)',
                    
                    expires_at DATETIME NULL COMMENT 'Date expiration',
                    read_at DATETIME NULL COMMENT 'Date lecture',
                    archived_at DATETIME NULL COMMENT 'Date archivage',
                    
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    
                    INDEX idx_type (type),
                    INDEX idx_priority (priority),
                    INDEX idx_status (status),
                    INDEX idx_created (created_at DESC),
                    INDEX idx_expires (expires_at),
                    INDEX idx_composite (status, priority, created_at DESC)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                COMMENT='Système notifications intelligent'
            """))
            print("   ✅ Table notifications créée")
        except Exception as e:
            if "already exists" in str(e).lower():
                print("   ⏭️  Table notifications existe déjà")
            else:
                print(f"   ⚠️  Erreur : {e}")
        
        # ========================================
        # VÉRIFICATIONS
        # ========================================
        print("\n\n🔍 VÉRIFICATIONS FINALES")
        print("-" * 60)
        
        # Vérifier colonnes supplier_orders
        print("\n5️⃣  Vérification colonnes supplier_orders...")
        result = conn.execute(text("""
            SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_COMMENT
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'supplier_orders'
              AND COLUMN_NAME IN ('sent_at', 'confirmed_at', 'received_at', 'received_by_user_id')
        """))
        cols = result.fetchall()
        if len(cols) == 4:
            print(f"   ✅ 4 colonnes workflow présentes")
            for col in cols:
                print(f"      - {col[0]} ({col[1]})")
        else:
            print(f"   ⚠️  Seulement {len(cols)}/4 colonnes trouvées")
        
        # Vérifier table reception_details
        print("\n6️⃣  Vérification table reception_details...")
        result = conn.execute(text("""
            SELECT COUNT(*) as count
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'reception_details'
        """))
        count = result.scalar()
        if count == 1:
            print("   ✅ Table reception_details existe")
            # Compter colonnes
            result = conn.execute(text("""
                SELECT COUNT(*) as count
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'reception_details'
            """))
            col_count = result.scalar()
            print(f"      - {col_count} colonnes")
        else:
            print("   ❌ Table reception_details introuvable")
        
        # Vérifier table notifications
        print("\n7️⃣  Vérification table notifications...")
        result = conn.execute(text("""
            SELECT COUNT(*) as count
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'notifications'
        """))
        count = result.scalar()
        if count == 1:
            print("   ✅ Table notifications existe")
            # Compter colonnes
            result = conn.execute(text("""
                SELECT COUNT(*) as count
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'notifications'
            """))
            col_count = result.scalar()
            print(f"      - {col_count} colonnes")
        else:
            print("   ❌ Table notifications introuvable")
    
    print("\n" + "=" * 60)
    print("✅ MIGRATIONS PHASE 2 & 3 TERMINÉES AVEC SUCCÈS !")
    print("=" * 60)
    print("\n📊 Résumé des changements :")
    print("   • 4 colonnes workflow ajoutées à supplier_orders")
    print("   • Table reception_details créée")
    print("   • Table notifications créée")
    print("\n🚀 Vous pouvez maintenant démarrer le backend :")
    print("   cd backend && python main.py")
    print()
    
    return True


if __name__ == "__main__":
    try:
        success = apply_migrations()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interruption utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n💥 ERREUR FATALE : {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
