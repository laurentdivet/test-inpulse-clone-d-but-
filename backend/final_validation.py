#!/usr/bin/env python
"""Validation finale : combien de tests passent ?"""
import subprocess
import sys
import re

print("=" * 80)
print("🎯 VALIDATION FINALE - TESTS BACKEND")
print("=" * 80)

result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/", "-q", "--tb=no"],
    capture_output=True,
    text=True,
    timeout=180
)

output = result.stdout + result.stderr
print(output[-2000:])  # Dernières 2000 chars

# Extraire le résumé
match = re.search(r'(\d+) passed', output)
passed = int(match.group(1)) if match else 0

match = re.search(r'(\d+) failed', output)
failed = int(match.group(1)) if match else 0

total = passed + failed

print("\n" + "=" * 80)
print(f"📊 RÉSULTAT FINAL : {passed}/{total} tests passent ({passed*100//total if total else 0}%)")
if failed == 0:
    print("🎉 PERFECTION ! 100% DE RÉUSSITE !")
else:
    print(f"⚠️  {failed} test(s) échoue(nt) encore")
print("=" * 80)

sys.exit(0 if failed == 0 else 1)
