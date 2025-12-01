#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script Master - Applique TOUTES les corrections nécessaires
"""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent

def run_script(script_name, description):
    """Exécute un script Python et affiche le résultat."""
    print(f"\n{'='*60}")
    print(f"🔧 {description}")
    print(f"{'='*60}")
    
    script_path = PROJECT_ROOT / script_name
    if not script_path.exists():
        print(f"❌ Script {script_name} introuvable!")
        return False
    
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            check=True
        )
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de l'exécution de {script_name}:")
        print(e.stdout)
        print(e.stderr)
        return False

def main():
    print("""
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║         🛠️  SCRIPT MASTER DE CORRECTIONS - DÉLICE'GO       ║
║                                                            ║
║  Ce script applique automatiquement toutes les            ║
║  corrections nécessaires pour faire passer les tests      ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    corrections = [
        ("apply_schema_fixes.py", "Ajout des tables et colonnes MySQL manquantes"),
        ("fix_total_cost.py", "Correction total_cost → total_amount"),
        ("fix_stock_movement_fields.py", "Correction reference/notes → source/comment"),
    ]
    
    success_count = 0
    
    for script, description in corrections:
        if run_script(script, description):
            success_count += 1
        else:
            print(f"\n⚠️  La correction '{description}' a échoué.")
            response = input("Continuer quand même ? (o/n): ")
            if response.lower() != 'o':
                print("\n❌ Interruption du processus de correction.")
                sys.exit(1)
    
    print(f"\n{'='*60}")
    print(f"✅ {success_count}/{len(corrections)} corrections appliquées avec succès!")
    print(f"{'='*60}")
    
    print("""
📋 Prochaines étapes:

1. Vérifier les corrections appliquées
2. Relancer les tests:
   cd backend && pytest -vv tests/ --tb=short

3. Si des erreurs auth 404 persistent:
   - Vérifier le montage des routes dans main.py
   - Inspecter conftest.py

4. Consulter CORRECTIONS_APPLIQUEES.md pour plus de détails
    """)

if __name__ == "__main__":
    main()
