#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Réparation automatique des imports :
 - remplace backend.core.database → backend.db
 - ignore les fichiers non UTF-8
"""

from __future__ import annotations
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"

TARGET = "backend.core.database"
REPLACEMENT = "backend.db"


def fix_file(path: Path) -> int:
    """Corrige un fichier Python. Ignore les fichiers non UTF-8."""
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print(f"⚠️  Ignoré (encodage non UTF-8) : {path}")
        return 0

    if TARGET not in content:
        return 0

    new_content = content.replace(TARGET, REPLACEMENT)
    path.write_text(new_content, encoding="utf-8")

    return 1


def main():
    print("\n🔍 Scan des fichiers Python dans backend/ ...")

    fixed = 0
    skipped = 0

    for path in BACKEND.rglob("*.py"):
        result = fix_file(path)
        if result == 1:
            print(f"✅ Corrigé : {path}")
            fixed += 1
        else:
            skipped += 1

    print("\n=== RÉSULTAT ===")
    print(f"✔ Import corrigés : {fixed}")
    print(f"✔ Fichiers ignorés (UTF-8 invalide ou non concernés) : {skipped}")
    print("================\n")


if __name__ == "__main__":
    main()
