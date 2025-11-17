#!/usr/bin/env python3
"""Test rapide des corrections appliquées"""

import sys
import subprocess

def run_sql_query(query, database="inpulse"):
    """Exécute une requête SQL et retourne le résultat"""
    cmd = f'mysql -u root -p123456 -D {database} -e "{query}"'
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout, result.stderr

print("🔍 Vérification des corrections appliquées...\n")

# 1. Vérifier colonne full_name dans users
print("1️⃣ Vérification colonne full_name dans users...")
stdout, stderr = run_sql_query("SHOW COLUMNS FROM users WHERE Field='full_name';", "inpulse")
if "full_name" in stdout:
    print("✅ Colonne full_name existe dans inpulse.users")
else:
    print(f"❌ Colonne full_name manquante dans inpulse.users\n{stderr}")

stdout, stderr = run_sql_query("SHOW COLUMNS FROM users WHERE Field='full_name';", "inpulse_test")
if "full_name" in stdout:
    print("✅ Colonne full_name existe dans inpulse_test.users")
else:
    print(f"❌ Colonne full_name manquante dans inpulse_test.users\n{stderr}")

# 2. Vérifier vue forecast_vs_actual_summary
print("\n2️⃣ Vérification vue forecast_vs_actual_summary...")
stdout, stderr = run_sql_query("SHOW FULL TABLES WHERE Table_type = 'VIEW' AND Tables_in_inpulse_test LIKE 'forecast_vs_actual_summary';", "inpulse_test")
if "forecast_vs_actual_summary" in stdout:
    print("✅ Vue forecast_vs_actual_summary existe dans inpulse_test")
else:
    print(f"❌ Vue forecast_vs_actual_summary manquante\n{stderr}")

# 3. Test import fichier modifié
print("\n3️⃣ Test import test_api_customer_orders...")
try:
    from backend.tests.test_api_customer_orders import client
    print("✅ Import TestClient réussi")
except Exception as e:
    print(f"❌ Erreur import: {e}")

print("\n✅ Vérifications terminées!")
