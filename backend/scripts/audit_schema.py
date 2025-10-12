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
from typing import Tuple, List, Dict, Any

import sqlalchemy as sa
from sqlalchemy import inspect, Table, CheckConstraint
from sqlalchemy.exc import SQLAlchemyError

# ============================================================
# 🩹 Patch SQLAlchemy : autoriser la redéclaration de tables
# ============================================================
_original_new = Table.__new__
def _patched_new(cls, *args, **kwargs):
    """Permet aux modèles d'être redéclarés sans erreur (utile lors des reload)."""
    kwargs.setdefault("extend_existing", True)
    return _original_new(cls, *args, **kwargs)
Table.__new__ = _patched_new

# ============================================================
# 🔧 Préparation environnement et chemins
# ============================================================
sys.dont_write_bytecode = True  # désactive les .pyc

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))           # backend/scripts
BACKEND_DIR = os.path.dirname(CURRENT_DIR)                         # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))    # racine projet

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# ============================================================
# 📦 Import du moteur et du Base
# ============================================================
try:
    from backend.db import engine, Base
except ImportError as e:
    print(f"💥 Impossible d’importer le backend : {e}")
    sys.exit(1)

# ============================================================
# 📚 Rechargement dynamique des modèles
# ============================================================
MODELS_PACKAGE = "backend.models"
try:
    package = importlib.import_module(MODELS_PACKAGE)
except ImportError as e:
    print(f"💥 Impossible de charger le package {MODELS_PACKAGE} : {e}")
    sys.exit(1)

# Force le rechargement pour éviter le cache Python
importlib.reload(package)
for _, module_name, _ in pkgutil.iter_modules(package.__path__):
    full_name = f"{MODELS_PACKAGE}.{module_name}"
    try:
        importlib.reload(importlib.import_module(full_name))
    except Exception as e:
        print(f"⚠️  Erreur lors du chargement du modèle {full_name} : {e}")

# ============================================================
# 🎨 Couleurs terminal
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
# 🧠 Normalisation / tolérances MySQL
# ============================================================
_type_varchar_re = re.compile(r"^varchar\((\d+)\)", re.I)
_type_char_re = re.compile(r"^char\((\d+)\)", re.I)
_type_enum_re = re.compile(r"^enum\(", re.I)
_type_tinyint_re = re.compile(r"^tinyint(?:\((\d+)\))?$", re.I)
_type_bool_re = re.compile(r"^bool(?:ean)?$", re.I)

def _strip_collation(db_type_str: str) -> str:
    return re.split(r"\s+collate\s+", db_type_str, flags=re.I)[0].strip()

def _normalize_type_name(t: str) -> str:
    return _strip_collation(t).strip().replace('"', "").replace("'", "").lower()

def _varchar_len(t: str) -> int | None:
    m = _type_varchar_re.match(t)
    return int(m.group(1)) if m else None

def _char_len(t: str) -> int | None:
    m = _type_char_re.match(t)
    return int(m.group(1)) if m else None

def _is_tinyint_one(t: str) -> bool:
    m = _type_tinyint_re.match(t)
    if not m:
        return False
    size = m.group(1)
    return (size is None) or (size and int(size) == 1)

def types_equivalent(orm_type: str, db_type: str) -> bool:
    """
    Détermine si deux types sont logiquement équivalents.
    Tolérances :
      - BOOLEAN ↔ TINYINT(1)
      - ENUM(...) ↔ VARCHAR(n)/CHAR(n) (souvent mappés différemment ORM↔MySQL)
      - VARCHAR(n) ↔ VARCHAR(n)
      - CHAR(n) ↔ CHAR(n)
      - types strictement égaux
    """
    o = _normalize_type_name(orm_type)
    d = _normalize_type_name(db_type)

    # bool/ tinyint(1)
    if (_type_bool_re.match(o) and _is_tinyint_one(d)) or (_type_bool_re.match(d) and _is_tinyint_one(o)):
        return True

    # enum vs varchar/char
    if (_type_enum_re.match(o) and (_type_varchar_re.match(d) or _type_char_re.match(d))) or \
       (_type_enum_re.match(d) and (_type_varchar_re.match(o) or _type_char_re.match(o))):
        return True

    # varchar lengths
    if o.startswith("varchar(") and d.startswith("varchar("):
        return _varchar_len(o) == _varchar_len(d)

    # char lengths
    if o.startswith("char(") and d.startswith("char("):
        return _char_len(o) == _char_len(d)

    # identical strings
    return o == d

# ============================================================
# 🎛️ Règles de filtrage (ignores & allowlists)
# ============================================================
IGNORED_TABLES_EXTRA = {"alembic_version"}

# Index qu'on ignore (contraintes uniques / techniques ou legacy)
IGNORED_INDEX_PREFIXES = (
    "uq_", "unique_", "fk_", "ix_foreignkey_", "ck_",  # constraints & check
    "ix_menu_items_",  # anciens index legacy (nommage différent côté DB)
)
IGNORED_INDEX_NAMES = {"primary"}  # MySQL retourne parfois 'PRIMARY'

# Colonnes supplémentaires “métier” autorisées (conservées en DB mais non ORM)
IGNORED_EXTRA_COLUMNS: Dict[str, List[str]] = {
    "menu_items": ["cost_price"],
    # sécurité vis-à-vis de doublons historiques
    "pipeline_runs": ["start_time", "end_time", "duration"],
}

def is_ignored_index_name(name: str) -> bool:
    n = (name or "").lower()
    if n in IGNORED_INDEX_NAMES:
        return True
    return any(n.startswith(p) for p in IGNORED_INDEX_PREFIXES)

# ============================================================
# 🔍 Comparaison ORM ↔ DB
# ============================================================
def compare_columns(table_name, insp, model_table) -> Tuple[List[str], List[str], List[Tuple[str, str, str]]]:
    try:
        db_columns = {col["name"]: col for col in insp.get_columns(table_name)}
    except SQLAlchemyError as e:
        print(f"{RED}💥 Erreur lecture colonnes de {table_name}: {e}{RESET}")
        return [], [], []

    model_columns = {col.name: col for col in model_table.columns}

    missing_in_db = [c for c in model_columns if c not in db_columns]
    extra_in_db_raw = [c for c in db_columns if c not in model_columns]

    # Whitelist “extra métier”
    extra_in_db = [
        c for c in extra_in_db_raw
        if c not in IGNORED_EXTRA_COLUMNS.get(table_name, [])
    ]

    type_differences = []
    for name, col in model_columns.items():
        if name in db_columns:
            db_type = str(db_columns[name]["type"])
            orm_type = str(col.type)
            if not types_equivalent(orm_type, db_type):
                type_differences.append((name, orm_type, db_type))

    return missing_in_db, extra_in_db, type_differences


def compare_indexes(table_name, insp, model_table) -> Tuple[List[str], List[str]]:
    # Index DB
    try:
        db_indexes_list = insp.get_indexes(table_name)  # [{'name','unique','column_names',...}]
    except SQLAlchemyError as e:
        print(f"{RED}💥 Erreur lecture index de {table_name}: {e}{RESET}")
        return [], []

    db_index_names = set()
    for idx in db_indexes_list:
        name = (idx.get("name") or "").lower()
        if not name or is_ignored_index_name(name):
            continue
        db_index_names.add(name)

    # Index ORM (Index + UniqueConstraint nommés) — on ignore CheckConstraint
    orm_index_names = set()
    for idx in model_table.indexes:
        nm = (idx.name or f"idx_{'_'.join(col.name for col in idx.columns)}").lower()
        if not is_ignored_index_name(nm):
            orm_index_names.add(nm)

    for cons in model_table.constraints:
        # ignorer explicitement les CHECK (cause des faux "index manquants" ex: ck_orders_status_values)
        if isinstance(cons, CheckConstraint):
            continue
        cname = getattr(cons, "name", None)
        if cname:
            cname = cname.lower()
            if not is_ignored_index_name(cname):
                orm_index_names.add(cname)

    # Différences
    extra_in_db = sorted(n for n in db_index_names if n not in orm_index_names)
    missing_in_db = sorted(n for n in orm_index_names if n not in db_index_names)
    return missing_in_db, extra_in_db

# ============================================================
# 🚀 Fonction principale
# ============================================================
def main(export_json: bool = False):
    insp = inspect(engine)
    db_tables = set(insp.get_table_names())
    model_tables = set(Base.metadata.tables.keys())

    effective_extra = (db_tables - model_tables) - IGNORED_TABLES_EXTRA

    print(f"\n{BOLD}{CYAN}🧠 Vérification du schéma SQLAlchemy ↔ MySQL{RESET}")
    print("=" * 75)

    missing_in_db = model_tables - db_tables
    total_tables = len(model_tables)
    conformes = 0
    divergentes = 0
    divergent_tables_list: List[str] = []
    results: Dict[str, Any] = {}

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

        has_diff = any([missing_cols, extra_cols, type_diff, missing_idx, extra_idx])
        if has_diff:
            divergentes += 1
            divergent_tables_list.append(table_name)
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

    health_score = round((conformes / total_tables) * 100, 1) if total_tables else 0.0
    color = GREEN if health_score >= 95 else (YELLOW if health_score >= 75 else RED)
    print(f"\n{BOLD}{color}💡 SCORE GLOBAL DE COHÉRENCE : {health_score}%{RESET}")
    print("=" * 75)
    print("🏁 Vérification terminée.\n")

    if export_json:
        export_dir = os.path.join(BACKEND_DIR, "exports")
        os.makedirs(export_dir, exist_ok=True)
        filename = f"schema_audit_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json"
        filepath = os.path.join(export_dir, filename)

        payload = {
            "timestamp": datetime.now().isoformat(),
            "global_score": health_score,         # clé conviviale
            "health_score": health_score,         # rétro-compat
            "tables_ok": conformes,
            "tables_total": total_tables,
            "divergent_tables": sorted(divergent_tables_list),
            "summary": {
                "total_tables": total_tables,
                "conformes": conformes,
                "divergentes": divergentes,
                "missing": sorted(list(missing_in_db)),
                "extra": sorted(list(effective_extra)),
            },
            "details": results,
        }

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
            print(f"{CYAN}📁 Rapport exporté : {filepath}{RESET}")
        except Exception as e:
            print(f"{RED}💥 Erreur export JSON : {e}{RESET}")

# ============================================================
# 🧪 CLI
# ============================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit du schéma SQLAlchemy ↔ MySQL (Inpulse-AI Clone style)")
    parser.add_argument("--export-json", action="store_true", help="Exporte les résultats dans backend/exports/")
    args = parser.parse_args()
    main(export_json=args.export_json)
