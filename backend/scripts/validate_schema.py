#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Script : audit_schema.py
------------------------------------------------------------
🧠 Vérification complète du schéma SQLAlchemy ↔ MySQL
Inspiré du comportement de validation interne d’Inpulse.ai.

✅ Compare les tables, colonnes et index ORM ↔ DB
💾 Option --export-json pour export CI/CD

Usage :
    PYTHONPATH=. python3 backend/scripts/audit_schema.py --export-json
============================================================
"""

import os
import sys
import re
import json
import argparse
import importlib
import pkgutil
from datetime import datetime
from typing import Tuple, List, Dict

from sqlalchemy import inspect, Table
from sqlalchemy.exc import SQLAlchemyError

# ============================================================
# 🩹 Patch SQLAlchemy : autoriser la redéclaration de tables
# ============================================================
_original_new = Table.__new__


def _patched_new(cls, *args, **kwargs):
    """Permet aux modèles d'être redéclarés sans erreur."""
    kwargs.setdefault("extend_existing", True)
    return _original_new(cls, *args, **kwargs)


Table.__new__ = _patched_new

# ============================================================
# 🔧 Configuration des chemins
# ============================================================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))           # backend/scripts
BACKEND_DIR = os.path.dirname(CURRENT_DIR)                         # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))    # racine projet

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# ============================================================
# 📦 Import du moteur & du Base centralisé
# ============================================================
try:
    from backend.db import engine, Base
except ImportError as e:
    print(f"💥 Impossible d’importer le backend : {e}")
    sys.exit(1)

# ============================================================
# 📚 Chargement dynamique des modèles SQLAlchemy
# ============================================================
MODELS_PACKAGE = "backend.models"

try:
    package = importlib.import_module(MODELS_PACKAGE)
except ImportError as e:
    print(f"💥 Impossible de charger le package {MODELS_PACKAGE} : {e}")
    sys.exit(1)

for _, module_name, _ in pkgutil.iter_modules(package.__path__):
    full_name = f"{MODELS_PACKAGE}.{module_name}"
    if full_name not in sys.modules:
        try:
            importlib.import_module(full_name)
        except Exception as e:
            print(f"⚠️  Erreur lors du chargement du modèle {full_name} : {e}")

# ============================================================
# 🎨 Couleurs terminal (mode sécurisé sur Windows/CI)
# ============================================================
if os.name == "nt" or os.getenv("CI"):
    GREEN = YELLOW = RED = CYAN = RESET = BOLD = ""
else:
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    RESET = "\033[0m"
    BOLD = "\033[1m"

# ============================================================
# 🧠 Normalisation / tolérances de types (spécifique MySQL)
# ============================================================
_type_varchar_re = re.compile(r"^varchar\((\d+)\)", re.I)
_type_tinyint_re = re.compile(r"^tinyint(?:\((\d+)\))?$", re.I)


def _strip_collation(db_type_str: str) -> str:
    """Retire la partie 'COLLATE ...' éventuellement incluse dans la représentation."""
    return re.split(r"\s+collate\s+", db_type_str, flags=re.I)[0].strip()


def _normalize_type_name(t: str) -> str:
    """Met en forme un nom de type pour comparaison robuste."""
    return _strip_collation(t).strip().replace('"', "").replace("'", "").lower()


def _varchar_len(t: str) -> int | None:
    m = _type_varchar_re.match(t)
    return int(m.group(1)) if m else None


def _is_tinyint_one(t: str) -> bool:
    m = _type_tinyint_re.match(t)
    if not m:
        return False
    size = m.group(1)
    return (size is None) or (size and int(size) == 1)


def types_equivalent(orm_type: str, db_type: str) -> bool:
    """
    Détermine si deux représentations de type sont logiquement équivalentes
    selon les règles MySQL / SQLAlchemy de ce projet.
    """
    o = _normalize_type_name(orm_type)
    d = _normalize_type_name(db_type)

    # 1) BOOLEAN ≡ TINYINT(1)
    if (o == "boolean" and _is_tinyint_one(d)) or (d == "boolean" and _is_tinyint_one(o)):
        return True

    # 2) VARCHAR(n) vs VARCHAR(n) (ignorer la collation)
    if o.startswith("varchar(") and d.startswith("varchar("):
        return _varchar_len(o) == _varchar_len(d)

    # 3) TEXT vs TEXT-like (on reste strict : 'text' == 'text')
    if o == d:
        return True

    # 4) DATETIME vs DATETIME (parfois 'datetime' vs 'datetime()' → déjà normalisé)
    # (règle générique couverte par o == d)

    # 5) Optionnel : ENUM vs VARCHAR(n) — on peut être strict, ou tolérant.
    # Ici on reste strict par défaut (si nécessaire, ajouter une règle).

    return False


# ============================================================
# 🧩 Fonctions de comparaison
# ============================================================
def compare_columns(table_name, insp, model_table) -> Tuple[List[str], List[str], List[Tuple[str, str, str]]]:
    """Compare les colonnes ORM ↔ DB (avec tolérances)."""
    try:
        db_columns = {col["name"]: col for col in insp.get_columns(table_name)}
    except SQLAlchemyError as e:
        print(f"{RED}💥 Erreur lecture colonnes de {table_name}: {e}{RESET}")
        return [], [], []

    model_columns = {col.name: col for col in model_table.columns}

    missing_in_db = [c for c in model_columns if c not in db_columns]
    extra_in_db = [c for c in db_columns if c not in model_columns]

    type_differences = []
    for name, col in model_columns.items():
        if name in db_columns:
            db_type = str(db_columns[name]["type"])
            orm_type = str(col.type)

            # Tolérance : si types "équivalents", on ne les remonte pas comme divergents.
            if not types_equivalent(orm_type, db_type):
                type_differences.append((name, orm_type, db_type))

    return missing_in_db, extra_in_db, type_differences


def compare_indexes(table_name, insp, model_table) -> Tuple[List[str], List[str]]:
    """Compare les index ORM ↔ DB (noms et présence)."""
    try:
        db_indexes = {idx["name"]: idx for idx in insp.get_indexes(table_name)}
    except SQLAlchemyError as e:
        print(f"{RED}💥 Erreur lecture index de {table_name}: {e}{RESET}")
        return [], []

    model_indexes = {
        (idx.name or f"idx_{'_'.join(col.name for col in idx.columns)}"): idx
        for idx in model_table.indexes
    }

    extra_in_db = [i for i in db_indexes if i not in model_indexes]
    missing_in_db = [i for i in model_indexes if i not in db_indexes]
    return missing_in_db, extra_in_db


# ============================================================
# 🚀 Fonction principale
# ============================================================
def main(export_json: bool = False):
    insp = inspect(engine)
    db_tables = set(insp.get_table_names())
    model_tables = set(Base.metadata.tables.keys())

    # Ignorer la table système Alembic dans le delta "supplémentaires"
    IGNORED_EXTRA = {"alembic_version"}
    effective_extra = (db_tables - model_tables) - IGNORED_EXTRA

    print(f"\n{BOLD}{CYAN}🧠 Vérification du schéma SQLAlchemy ↔ MySQL{RESET}")
    print("=" * 75)

    missing_in_db = model_tables - db_tables

    total_tables = len(model_tables)
    conformes = 0
    divergentes = 0
    results: Dict[str, dict] = {}

    # --- Comparaison structurelle globale ---
    if missing_in_db:
        print(f"{RED}❌ Tables manquantes :{RESET} {', '.join(sorted(missing_in_db))}")
    else:
        print(f"{GREEN}✅ Toutes les tables ORM sont présentes en base.{RESET}")

    if effective_extra:
        print(f"{YELLOW}⚠️ Tables supplémentaires en base :{RESET} {', '.join(sorted(effective_extra))}")

    print(f"\n{BOLD}🔍 Détails des colonnes et index :{RESET}")
    print("-" * 75)

    for table_name in sorted(model_tables):
        if table_name not in db_tables:
            continue

        model_table = Base.metadata.tables[table_name]
        missing_cols, extra_cols, type_diff = compare_columns(table_name, insp, model_table)
        missing_idx, extra_idx = compare_indexes(table_name, insp, model_table)

        table_result = {
            "missing_columns": missing_cols,
            "extra_columns": extra_cols,
            "type_differences": [
                {"column": c, "orm_type": orm, "db_type": db}
                for c, orm, db in type_diff
            ],
            "missing_indexes": missing_idx,
            "extra_indexes": extra_idx,
        }

        if any([missing_cols, extra_cols, type_diff, missing_idx, extra_idx]):
            divergentes += 1
            print(f"{YELLOW}⚠️ Table {table_name}:{RESET}")
            if missing_cols:
                print(f"   ➕ Colonnes manquantes : {missing_cols}")
            if extra_cols:
                print(f"   ➖ Colonnes en trop : {extra_cols}")
            for col, orm_t, db_t in type_diff:
                print(f"   🔄 {col}: ORM={orm_t} vs DB={db_t}")
            if missing_idx:
                print(f"   📌 Index manquants : {missing_idx}")
            if extra_idx:
                print(f"   🧹 Index en trop : {extra_idx}")
        else:
            conformes += 1
            print(f"{GREEN}✅ Table {table_name} : conforme{RESET}")

        results[table_name] = table_result

    # --- Résumé global ---
    print("\n" + "=" * 75)
    print(f"{BOLD}{CYAN}📊 RÉSUMÉ DE VALIDATION DU SCHÉMA{RESET}")
    print("-" * 75)
    print(f"{GREEN}✅ Tables conformes : {conformes}/{total_tables}{RESET}")
    print(f"{YELLOW}⚠️ Tables divergentes : {divergentes}{RESET}")
    print(f"{RED}❌ Tables manquantes : {len(missing_in_db)}{RESET}")
    print(f"{YELLOW}🧩 Tables supplémentaires : {len(effective_extra)}{RESET}")

    health_score = round((conformes / total_tables) * 100, 1) if total_tables else 0
    color = GREEN if health_score >= 99.9 else YELLOW if health_score > 75 else RED
    print(f"\n{BOLD}{color}💡 SCORE GLOBAL DE COHÉRENCE : {health_score}%{RESET}")
    print("=" * 75)
    print("🏁 Vérification terminée.\n")

    # --- Export JSON (pour CI/CD ou audit) ---
    if export_json:
        export_dir = os.path.join(BACKEND_DIR, "exports")
        os.makedirs(export_dir, exist_ok=True)
        filename = f"schema_audit_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json"
        filepath = os.path.join(export_dir, filename)

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "timestamp": datetime.now().isoformat(),
                        "health_score": health_score,
                        "summary": {
                            "total_tables": total_tables,
                            "conformes": conformes,
                            "divergentes": divergentes,
                            "missing": sorted(list(missing_in_db)),
                            "extra": sorted(list(effective_extra)),
                        },
                        "details": results,
                    },
                    f,
                    indent=2,
                    ensure_ascii=False,
                )
            print(f"{CYAN}📁 Rapport exporté : {filepath}{RESET}")
        except Exception as e:
            print(f"{RED}💥 Erreur export JSON : {e}{RESET}")

# ============================================================
# 🧪 CLI
# ============================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Audit du schéma SQLAlchemy ↔ MySQL (Inpulse-AI Clone style)"
    )
    parser.add_argument(
        "--export-json",
        action="store_true",
        help="Exporte les résultats dans backend/exports/ (CI/CD friendly)",
    )
    args = parser.parse_args()
    main(export_json=args.export_json)
