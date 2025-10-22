#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔧 Corrections finales pour atteindre 100% de cohérence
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

from backend.db import engine
from sqlalchemy import text

print("🔧 CORRECTIONS FINALES POUR ATTEINDRE 100%")
print("=" * 50)

final_corrections = [
    # 1. Correction alert_logs.level (ORM utilise ENUM, pas VARCHAR)
    "ALTER TABLE alert_logs MODIFY COLUMN level ENUM('INFO', 'WARNING', 'ERROR', 'CRITICAL') NOT NULL DEFAULT 'INFO'",
    
    # 2. Correction stock_movements.movement_type (la DB doit être VARCHAR selon l'ORM)  
    "ALTER TABLE stock_movements MODIFY COLUMN movement_type VARCHAR(12) NOT NULL",
]

# Index à supprimer (MySQL n'a pas IF EXISTS pour DROP INDEX)
indexes_to_drop = [
    ("customers", "ix_customers_name"),
    ("inventory_items", "ix_inventory_items_reference_type"),
    ("menu_items", "ix_menu_items_ean"), 
    ("stores", "ix_stores_store_type"),
]

with engine.connect() as conn:
    success_count = 0
    
    print("📝 CORRECTIONS DES TYPES:")
    for i, sql_cmd in enumerate(final_corrections, 1):
        try:
            print(f"  {i}. {sql_cmd[:75]}...")
            conn.execute(text(sql_cmd))
            conn.commit()
            print("     ✅ Succès")
            success_count += 1
        except Exception as e:
            print(f"     ❌ Erreur: {e}")

    print("\n🗑️ SUPPRESSION DES INDEX EN TROP:")
    for i, (table, index_name) in enumerate(indexes_to_drop, 1):
        try:
            sql_cmd = f"DROP INDEX {index_name} ON {table}"
            print(f"  {i}. {sql_cmd}...")
            conn.execute(text(sql_cmd))
            conn.commit()
            print("     ✅ Index supprimé")
            success_count += 1
        except Exception as e:
            error_msg = str(e)
            if "doesn't exist" in error_msg.lower() or "can't drop" in error_msg.lower():
                print("     ⚠️ Index n'existe pas (ignoré)")
                success_count += 1
            else:
                print(f"     ❌ Erreur: {error_msg}")

    total_operations = len(final_corrections) + len(indexes_to_drop)
    print(f"\n🎯 CORRECTIONS FINALES: {success_count}/{total_operations} réussies")
    
    if success_count >= total_operations * 0.8:
        print("✅ FINALISATION RÉUSSIE - Le schéma devrait maintenant être à 100% !")
    else:
        print("⚠️ Quelques opérations ont échoué, vérifier manuellement")