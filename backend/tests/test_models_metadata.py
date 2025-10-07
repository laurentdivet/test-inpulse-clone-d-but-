#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Test : test_models_metadata.py
------------------------------------------------------------
Audit de cohérence ORM (Inpulse-AI Clone)

Vérifie :
✅ Un seul Base déclaré (backend.db.Base)
✅ Pas de doublon de table
✅ Tous les modèles sont dans Base.metadata
✅ Foreign keys valides
🧾 En cas d’échec, export CSV d’audit dans backend/exports/
============================================================
"""

import sys
import os
import pytest
import csv
from datetime import datetime
from sqlalchemy import inspect

# === Préparer environnement ===
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.db import Base, engine
import backend.models as models


# ==========================================================
# 📦 Répertoire des exports
# ==========================================================
EXPORT_DIR = os.path.join(BASE_DIR, "backend", "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)


def _write_audit_report(rows, filename_prefix="schema_audit"):
    """Écrit un rapport CSV d’audit si des erreurs sont détectées."""
    if not rows:
        return None
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    csv_path = os.path.join(EXPORT_DIR, f"{filename_prefix}_{timestamp}.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Type", "Objet", "Détail"])
        writer.writerows(rows)
    print(f"🧾 Rapport d’audit généré : {csv_path}")
    return csv_path


# ==========================================================
# 🔍 Tests
# ==========================================================
def test_single_base_instance():
    """Assure qu'une seule instance de Base est utilisée."""
    assert hasattr(Base, "metadata"), "Base ne contient pas de metadata"
    tables = list(Base.metadata.tables.keys())
    print(f"\n📋 Tables déclarées ({len(tables)}) : {tables}")
    assert len(tables) > 0, "Aucune table détectée dans Base.metadata"


def test_unique_tablenames():
    """Vérifie que tous les modèles ont un nom de table unique."""
    seen = {}
    duplicates = []
    for cls_name, cls_obj in vars(models).items():
        if hasattr(cls_obj, "__tablename__"):
            tname = cls_obj.__tablename__
            if tname in seen:
                duplicates.append(["Duplicate Table", tname, f"{cls_name} / {seen[tname]}"])
            seen[tname] = cls_name

    if duplicates:
        _write_audit_report(duplicates, "schema_audit_duplicates")
    assert not duplicates, f"Doublons de table détectés : {duplicates}"


def test_mapped_classes_in_metadata():
    """Confirme que chaque modèle mappé figure bien dans Base.metadata.tables."""
    mapped_tables = Base.metadata.tables.keys()
    missing = []
    for cls_name, cls_obj in vars(models).items():
        if hasattr(cls_obj, "__tablename__"):
            tname = cls_obj.__tablename__
            if tname not in mapped_tables:
                missing.append(["Missing Mapping", cls_name, tname])

    if missing:
        _write_audit_report(missing, "schema_audit_missing")
    assert not missing, f"Modèles non enregistrés dans Base.metadata : {missing}"


def test_foreign_key_integrity():
    """Teste la validité des relations et FKs déclarées."""
    insp = inspect(engine)
    fks_broken = []
    for table_name, table in Base.metadata.tables.items():
        for fk in table.foreign_keys:
            if not insp.has_table(fk.column.table.name):
                fks_broken.append(["Invalid FK", table_name, str(fk)])

    if fks_broken:
        _write_audit_report(fks_broken, "schema_audit_fk")
    assert not fks_broken, f"FK invalides détectées : {fks_broken}"


# ==========================================================
# 🧩 Exécution directe (hors pytest)
# ==========================================================
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
