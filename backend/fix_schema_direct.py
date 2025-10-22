#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🔧 Script de correction directe du schéma
------------------------------------------------------------
Applique directement les corrections de schéma sans Alembic
============================================================
"""

import os
import sys
from pathlib import Path

# Configuration des chemins
CURRENT_DIR = Path(__file__).parent
BACKEND_DIR = CURRENT_DIR
PROJECT_ROOT = BACKEND_DIR.parent

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Chargement de la configuration
from dotenv import load_dotenv
load_dotenv(BACKEND_DIR / ".env")
load_dotenv(PROJECT_ROOT / ".env")

try:
    from backend.db import engine
    from sqlalchemy import text
    
    print("🔧 APPLICATION DES CORRECTIONS DE SCHÉMA VIA SQLALCHEMY")
    print("=" * 60)
    
    # Liste des commandes SQL à exécuter
    corrections = [
        # 1. Correction des types VARCHAR
        "ALTER TABLE alert_logs MODIFY COLUMN source VARCHAR(255) COLLATE utf8mb4_unicode_ci",
        "ALTER TABLE customer_orders MODIFY COLUMN payment_status VARCHAR(8) COLLATE utf8mb4_unicode_ci",  
        "ALTER TABLE customers MODIFY COLUMN first_name VARCHAR(120) COLLATE utf8mb4_unicode_ci NOT NULL",
        "ALTER TABLE customers MODIFY COLUMN last_name VARCHAR(120) COLLATE utf8mb4_unicode_ci NOT NULL",
        "ALTER TABLE orders MODIFY COLUMN status VARCHAR(9) COLLATE utf8mb4_unicode_ci",
        "ALTER TABLE recipe_ingredients MODIFY COLUMN unit VARCHAR(20) COLLATE utf8mb4_unicode_ci",
        "ALTER TABLE supplier_orders MODIFY COLUMN status VARCHAR(9) COLLATE utf8mb4_unicode_ci",
        
        # 2. Ajout des contraintes uniques
        "ALTER TABLE delivery_slots ADD CONSTRAINT uq_deliveryslot_unique UNIQUE (date, start_time, store_id)",
        
        # 3. Correction du type ENUM
        "ALTER TABLE stock_movements MODIFY COLUMN movement_type ENUM('IN', 'OUT', 'RESERVE', 'RELEASE', 'ADJUST', 'TRANSFER_OUT', 'TRANSFER_IN') NOT NULL",
    ]
    
    # Index à créer (on ignore les erreurs si déjà existants)
    indexes = [
        "CREATE INDEX ix_alertlog_inventory_item_id ON alert_logs(inventory_item_id)",
        "CREATE INDEX ix_customer_orders_created_at ON customer_orders(created_at)",
        "CREATE INDEX ix_customer_first_name ON customers(first_name)",
        "CREATE INDEX ix_customer_last_name ON customers(last_name)",
        "CREATE INDEX ix_orders_status ON orders(status)",
        "CREATE INDEX ix_pipeline_runs_start_time ON pipeline_runs(start_time)",
        "CREATE INDEX ix_supplier_orders_status ON supplier_orders(status)",
    ]
    
    # Index à supprimer (on ignore les erreurs si n'existent pas)
    indexes_to_drop = [
        "DROP INDEX ix_customers_name ON customers",
        "DROP INDEX ix_inventory_items_reference_type ON inventory_items",
        "DROP INDEX ix_menu_items_ean ON menu_items", 
        "DROP INDEX ix_stores_store_type ON stores",
    ]
    
    # Colonnes à supprimer (si elles existent)
    columns_to_drop = [
        "ALTER TABLE delivery_slots DROP COLUMN is_active",
        "ALTER TABLE inventory_items DROP COLUMN stock_quantity",
    ]
    
    with engine.connect() as conn:
        success_count = 0
        total_operations = len(corrections) + len(indexes) + len(indexes_to_drop) + len(columns_to_drop)
        
        print("\\n📝 1. CORRECTIONS DES TYPES ET CONTRAINTES")
        for i, sql_cmd in enumerate(corrections, 1):
            try:
                print(f"  {i:2d}. {sql_cmd[:70]}...")
                conn.execute(text(sql_cmd))
                conn.commit()
                print(f"      ✅ Succès")
                success_count += 1
            except Exception as e:
                error_msg = str(e)
                if any(keyword in error_msg.lower() for keyword in ["duplicate", "already exists", "exists"]):
                    print(f"      ⚠️ Déjà existant (ignoré)")
                    success_count += 1
                else:
                    print(f"      ❌ Erreur: {error_msg}")
        
        print("\\n📇 2. AJOUT DES INDEX MANQUANTS")
        for i, sql_cmd in enumerate(indexes, 1):
            try:
                print(f"  {i:2d}. {sql_cmd[:70]}...")
                conn.execute(text(sql_cmd))
                conn.commit()
                print(f"      ✅ Succès")
                success_count += 1
            except Exception as e:
                error_msg = str(e)
                if "duplicate key name" in error_msg.lower() or "already exists" in error_msg.lower():
                    print(f"      ⚠️ Index déjà existant (ignoré)")
                    success_count += 1
                else:
                    print(f"      ❌ Erreur: {error_msg}")
        
        print("\\n🗑️ 3. SUPPRESSION DES INDEX EN TROP")
        for i, sql_cmd in enumerate(indexes_to_drop, 1):
            try:
                print(f"  {i:2d}. {sql_cmd[:70]}...")
                conn.execute(text(sql_cmd))
                conn.commit()
                print(f"      ✅ Supprimé")
                success_count += 1
            except Exception as e:
                error_msg = str(e)
                if "can't drop" in error_msg.lower() or "doesn't exist" in error_msg.lower():
                    print(f"      ⚠️ Index n'existe pas (ignoré)")
                    success_count += 1
                else:
                    print(f"      ❌ Erreur: {error_msg}")
        
        print("\\n🗑️ 4. SUPPRESSION DES COLONNES OBSOLÈTES")
        for i, sql_cmd in enumerate(columns_to_drop, 1):
            try:
                print(f"  {i:2d}. {sql_cmd[:70]}...")
                conn.execute(text(sql_cmd))
                conn.commit()
                print(f"      ✅ Colonne supprimée")
                success_count += 1
            except Exception as e:
                error_msg = str(e)
                if "doesn't exist" in error_msg.lower() or "unknown column" in error_msg.lower():
                    print(f"      ⚠️ Colonne n'existe pas (ignoré)")
                    success_count += 1
                else:
                    print(f"      ❌ Erreur: {error_msg}")
        
        print(f"\\n🎯 RÉSULTAT FINAL: {success_count}/{total_operations} opérations réussies")
        
        if success_count >= total_operations * 0.8:  # 80% de succès
            print("✅ SYNCHRONISATION GLOBALEMENT RÉUSSIE !")
            success = True
        else:
            print("⚠️ Synchronisation partielle, vérifier les erreurs")
            success = False

except Exception as e:
    print(f"💥 Erreur lors de l'import: {e}")
    success = False

print(f"\n🏁 SCRIPT TERMINÉ (succès: {success})")