#!/usr/bin/env python3
"""Script de lancement pytest avec capture des résultats"""
import subprocess
import sys

def run_tests():
    """Lance pytest et affiche un résumé"""
    print("🧪 Lancement de la suite de tests complète...\n")
    
    cmd = [
        sys.executable, "-m", "pytest",
        "tests/",
        "-v",
        "--tb=line",
        "-x"  # Stop au premier échec pour debug rapide
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True, cwd="/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone/backend")
    
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    
    # Extraire résumé
    lines = result.stdout.split('\n')
    for line in lines[-20:]:
        if 'passed' in line or 'failed' in line or 'error' in line:
            print(f"\n📊 {line}")
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(run_tests())
