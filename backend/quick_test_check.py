#!/usr/bin/env python
"""Test rapide des 2 tests problématiques"""
import subprocess
import sys

tests = [
    "tests/test_forecast.py::test_forecast_sales_returns_list",
    "tests/test_forecast.py::test_sales_forecasts_table_populated"
]

print("=" * 80)
print("🧪 Test des 2 tests forecast corrigés")
print("=" * 80)

for test in tests:
    print(f"\n▶️  {test}")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", test, "-xvs"],
        timeout=30,
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        print(f"   ✅ PASSED")
    else:
        print(f"   ❌ FAILED")
        if result.stdout:
            print(result.stdout[-500:])

print("\n" + "=" * 80)
print("Lancement test complet...")
print("=" * 80)

result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/", "-q", "--tb=no"],
    timeout=120,
    capture_output=True,
    text=True
)

# Extraire la dernière ligne avec le résumé
lines = result.stdout.strip().split('\n')
summary = [l for l in lines if 'passed' in l or 'failed' in l]
if summary:
    print(f"\n🏁 RÉSULTAT FINAL: {summary[-1]}")
else:
    print(f"\n⚠️  Timeout ou erreur")

sys.exit(result.returncode)
