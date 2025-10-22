#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🔧 Script d'application de la migration de synchronisation
------------------------------------------------------------
Applique la migration complète et valide le résultat.
============================================================
"""

import os
import sys
import subprocess
from pathlib import Path

# Configuration des chemins
CURRENT_DIR = Path(__file__).parent
BACKEND_DIR = CURRENT_DIR
PROJECT_ROOT = BACKEND_DIR.parent

print("🔧 APPLICATION DE LA MIGRATION DE SYNCHRONISATION")
print("=" * 55)

def run_command(cmd, description):
    """Exécute une commande et affiche le résultat."""
    print(f"\n📝 {description}")
    print(f"💻 Commande: {cmd}")
    print("-" * 40)
    
    try:
        result = subprocess.run(
            cmd.split(),
            capture_output=True,
            text=True,
            cwd=BACKEND_DIR
        )
        
        if result.stdout:
            print("✅ Sortie:")
            print(result.stdout)
        
        if result.stderr:
            print("⚠️ Erreurs/Avertissements:")
            print(result.stderr)
        
        if result.returncode != 0:
            print(f"❌ Échec (code {result.returncode})")
            return False
        else:
            print("✅ Succès")
            return True
            
    except Exception as e:
        print(f"💥 Exception: {e}")
        return False

def main():
    """Fonction principale."""
    
    # 1. Vérifier l'état actuel d'Alembic
    print("\n1️⃣ VÉRIFICATION DE L'ÉTAT ALEMBIC")
    if not run_command("alembic current", "État actuel des migrations"):
        print("⚠️ Problème avec l'état Alembic, on continue quand même...")
    
    # 2. Appliquer la migration
    print("\n2️⃣ APPLICATION DE LA MIGRATION")
    if not run_command("alembic upgrade head", "Mise à jour vers la dernière migration"):
        print("❌ Échec de la migration. Arrêt.")
        return False
    
    # 3. Valider le schéma
    print("\n3️⃣ VALIDATION DU SCHÉMA APRÈS MIGRATION")
    if not run_command("python scripts/validate_schema.py", "Validation complète du schéma"):
        print("⚠️ La validation a échoué, mais la migration a peut-être réussi partiellement.")
    
    print("\n🎉 PROCESSUS TERMINÉ")
    print("Consultez la validation ci-dessus pour voir le score de cohérence final.")
    
    return True

if __name__ == "__main__":
    main()