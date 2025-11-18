#!/usr/bin/env python
"""Script pour exécuter tous les tests et afficher le résultat final."""
import sys
import pytest

if __name__ == "__main__":
    print("=" * 80)
    print("🚀 Lancement de tous les tests backend...")
    print("=" * 80)
    
    exit_code = pytest.main([
        "tests/",
        "-v",
        "--tb=short",
        "-q"
    ])
    
    print("\n" + "=" * 80)
    print(f"🏁 Tests terminés avec code de sortie: {exit_code}")
    print("=" * 80)
    
    sys.exit(exit_code)
