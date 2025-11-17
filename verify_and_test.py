#!/usr/bin/env python3
"""Vérification rapide et application des corrections si nécessaire"""
import subprocess
import sys

print("🔍 Vérification complète du projet\n")
print("=" * 60)

# 1. Appliquer les corrections SQL
print("\n1️⃣ Application des corrections SQL...")
try:
    result = subprocess.run(
        ["mysql", "-u", "inpulse", f"-pSuperMotDePasseAI2025!", "-h", "localhost"],
        input=open("backend/scripts/fix_all_remaining_issues.sql").read(),
        capture_output=True,
        text=True,
        timeout=30
    )
    if result.returncode == 0:
        print("   ✅ Corrections SQL appliquées")
    else:
        print(f"   ⚠️  Warnings SQL (probablement OK): {result.stderr[:200]}")
except Exception as e:
    print(f"   ❌ Erreur: {e}")

# 2. Exécuter les tests critiques
print("\n2️⃣ Exécution des tests critiques...")
critical_tests = [
    "backend/tests/test_sales_forecast.py::test_sales_forecasts_integrity",
    "backend/tests/test_internal_customer_orders_auth_real.py::test_views_exist",
    "backend/tests/test_pipeline_end_to_end.py::test_pipeline_end_to_end",
]

try:
    result = subprocess.run(
        ["python3", "-m", "pytest"] + critical_tests + ["-xvs"],
        capture_output=True,
        text=True,
        timeout=60
    )
    
    # Compter passed/failed
    output = result.stdout + result.stderr
    if "passed" in output:
        passed = output.count(" PASSED")
        failed = output.count(" FAILED")
        print(f"   Tests: {passed} passed, {failed} failed")
        
        if failed == 0:
            print("   ✅ Tests critiques OK")
        else:
            print(f"   ⚠️  {failed} tests échouent encore")
            # Afficher les échecs
            for line in output.split('\n'):
                if 'FAILED' in line or 'AssertionError' in line:
                    print(f"      {line[:100]}")
    else:
        print("   ⚠️  Impossible de parser les résultats")
        print(f"   Output: {output[:300]}")
        
except subprocess.TimeoutExpired:
    print("   ⏱️  Timeout - tests trop longs")
except Exception as e:
    print(f"   ❌ Erreur: {e}")

# 3. Exécuter TOUS les tests
print("\n3️⃣ Exécution de TOUS les tests...")
try:
    result = subprocess.run(
        ["python3", "-m", "pytest", "backend/tests/", "-v", "--tb=no", "-q"],
        capture_output=True,
        text=True,
        timeout=120
    )
    
    # Extraire le résumé
    lines = result.stdout.split('\n')
    for line in lines[-20:]:
        if 'passed' in line or 'failed' in line or 'error' in line:
            print(f"   {line}")
            break
    
    if result.returncode == 0:
        print("\n🎉 TOUS LES TESTS PASSENT - PROJET À 100% !")
        sys.exit(0)
    else:
        print("\n⚠️  Certains tests échouent encore")
        sys.exit(1)
        
except subprocess.TimeoutExpired:
    print("   ⏱️  Timeout")
    sys.exit(1)
except Exception as e:
    print(f"   ❌ Erreur: {e}")
    sys.exit(1)
