#!/usr/bin/env python3
"""
Script de validation rapide des corrections appliquées
"""

import os
import sys
from pathlib import Path

# Configuration pour utiliser la base de test
os.environ['DB_NAME'] = 'inpulse_test'

# Ajouter le répertoire racine au path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.db import get_engine
from sqlalchemy import text

def validate_corrections():
    """Vérifie rapidement que nos corrections ont été appliquées"""
    print("🔍 Validation des corrections dans inpulse_test...\n")
    
    engine = get_engine('inpulse_test')
    
    with engine.connect() as conn:
        # 1. Vérifier table pipeline_runs
        try:
            count = conn.execute(text("SELECT COUNT(*) FROM pipeline_runs")).fetchone()[0]
            print(f"✅ Table pipeline_runs: accessible ({count} enregistrements)")
        except Exception as e:
            print(f"❌ Table pipeline_runs: ERREUR - {e}")
        
        # 2. Vérifier vues analytics
        for vue in ['forecast_vs_actual_view', 'forecast_vs_actual_summary']:
            try:
                result = conn.execute(text(f"SELECT COUNT(*) FROM information_schema.views WHERE table_schema='inpulse_test' AND table_name='{vue}'")).fetchone()
                exists = result[0] > 0 if result else False
                status = "✅" if exists else "❌"
                print(f"{status} Vue {vue}: {'présente' if exists else 'MANQUANTE'}")
            except Exception as e:
                print(f"❌ Vue {vue}: ERREUR - {e}")
        
        # 3. Vérifier colonnes dashboard_global
        try:
            result = conn.execute(text("""
                SELECT COLUMN_NAME 
                FROM information_schema.columns 
                WHERE table_schema='inpulse_test' 
                AND table_name='dashboard_global'
            """)).fetchall()
            
            colonnes = [row[0] for row in result] if result else []
            colonnes_attendues = ['total_predicted_qty', 'total_predicted_revenue', 'forecast_date']
            
            for col in colonnes_attendues:
                status = "✅" if col in colonnes else "❌"
                print(f"{status} Colonne dashboard_global.{col}: {'présente' if col in colonnes else 'MANQUANTE'}")
                
        except Exception as e:
            print(f"❌ Vérification dashboard_global: ERREUR - {e}")
        
        # 4. Vérifier colonnes dashboard_products_top5
        try:
            result = conn.execute(text("""
                SELECT COLUMN_NAME 
                FROM information_schema.columns 
                WHERE table_schema='inpulse_test' 
                AND table_name='dashboard_products_top5'
            """)).fetchall()
            
            colonnes = [row[0] for row in result] if result else []
            colonnes_attendues = ['menu_item_name', 'total_predicted_revenue']
            
            for col in colonnes_attendues:
                status = "✅" if col in colonnes else "❌"
                print(f"{status} Colonne dashboard_products_top5.{col}: {'présente' if col in colonnes else 'MANQUANTE'}")
                
        except Exception as e:
            print(f"❌ Vérification dashboard_products_top5: ERREUR - {e}")

    print("\n🎯 Validation terminée!")

if __name__ == "__main__":
    validate_corrections()