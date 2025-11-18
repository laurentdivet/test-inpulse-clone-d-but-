#!/usr/bin/env python
"""Test final avec capture garantie"""
import sys
import subprocess

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("🧪 LANCEMENT TESTS BACKEND - CAPTURE GARANTIE")
    print("=" * 80 + "\n")
    
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-q", "--tb=line"],
        capture_output=False,  # Afficher directement
        text=True,
        timeout=180
    )
    
    print("\n" + "=" * 80)
    print(f"🏁 EXIT CODE: {result.returncode}")
    print("=" * 80)
    sys.exit(result.returncode)
