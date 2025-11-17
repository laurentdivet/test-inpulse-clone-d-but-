#!/usr/bin/env python3
"""
Script de vérification rapide du schéma inpulse_test
"""

import os
import sys
from pathlib import Path

# Ajouter le backend au path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

# Importer les modules backend
from backend.db import get_engine
from sqlalchemy import text

def check_schema():
    """Vérifie la présence des tables et vues dans inpulse_test"""
    print("🔍 Vérification du schéma inpulse_test...")
    
    # Utiliser la base de test
    os.environ['DB_NAME'] = 'inpulse_test'
    engine = get_engine('inpulse_test')
    
    with engine.connect() as conn:
        # Vérifier les tables principales
        tables_check = [
            'pipeline_runs',
            'purchases', 
            'customer_order_items'
        ]
        
        for table in tables_check:
            result = conn.execute(text(f"""
                SELECT COUNT(*) as exists 
                FROM information_schema.tables 
                WHERE table_schema='inpulse_test' AND table_name='{table}'
            """)).fetchone()
            exists = result[0] if result else 0
            status = "✅" if exists else "❌"
            print(f"{status} Table {table}: {'exists' if exists else 'missing'}")
        
        # Vérifier les vues analytics
        views_check = [
            'forecast_vs_actual_view',
            'forecast_vs_actual_summary',
            'dashboard_global',
            'dashboard_products_top5'
        ]
        
        for view in views_check:
            result = conn.execute(text(f"""
                SELECT COUNT(*) as exists 
                FROM information_schema.views 
                WHERE table_schema='inpulse_test' AND table_name='{view}'
            """)).fetchone()
            exists = result[0] if result else 0
            status = "✅" if exists else "❌"
            print(f"{status} Vue {view}: {'exists' if exists else 'missing'}")
            
        # Test de pipeline_runs
        try:
            count = conn.execute(text("SELECT COUNT(*) FROM pipeline_runs")).fetchone()[0]
            print(f"✅ pipeline_runs accessible, {count} enregistrements")
        except Exception as e:
            print(f"❌ Erreur pipeline_runs: {e}")

if __name__ == "__main__":
    check_schema()