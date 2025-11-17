#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Script : validate_schema.py  (v1.6-schema-stable)
------------------------------------------------------------
Audit complet du schéma SQLAlchemy ↔ MySQL pour Délice’Go.

Fonctionnalités :
  - Vérification tables / colonnes / types / index / uniques
  - Compatibilité SQLAlchemy 2.0
  - Gestion fallback engine via backend.db
  - Support CI/CD (JSON)
  - Messages colorés, option --quiet, patch extend_existing
============================================================
"""

import os
import sys
import re
import json
import argparse
import importlib
from datetime import datetime
from typing import Tuple, List, Dict, Any, Optional, Set

from sqlalchemy import inspect, Table
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.schema import UniqueConstraint, Index
from dotenv import load_dotenv


# ============================================================
# ⚙️ Préparation environnement
# ============================================================
sys.dont_write_bytecode = True

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(CURRENT_DIR)
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
dotenv_used = None

if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend, override=False)
    dotenv_used = dotenv_backend
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root, override=False)
    dotenv_used = dotenv_root


# ============================================================
# 🩹 Patch SQLAlchemy : autoriser la redéclaration
# ============================================================
_original_new = Table.__new__

def _patched_new(cls, *args, **kwargs):
    kwargs.setdefault("extend_existing", True)
    return _original_new(cls, *args, **kwargs)

Table.__new__ = _patched_new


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
# 🧠 Normalisation des types
# ============================================================
_type_varchar_re = re.compile(r"^varchar\((\d+)\)", re.I)
_type_numeric_re = re.compile(r"^(decimal|numeric|float|double)", re.I)
_type_tinyint_re = re.compile(r"^tinyint(?:\((\d+)\))?$", re.I)

def _strip_collation(t: str) -> str:
    return re.split(r"\s+collate\s+", t, flags=re.I)[0].strip()

def _normalize(t: str) -> str:
    return _strip_collation(t).replace('"', '').replace("'", '').lower()

def _varchar_len(t: str) -> Optional[int]:
    m = _type_varchar_re.match(t)
    return int(m.group(1)) if m else None

def _is_tinyint_one(t: str) -> bool:
    m = _type_tinyint_re.match(t)
    return bool(m) and (m.group(1) is None or int(m.group(1)) == 1)

def _is_bool_equiv(a: str, b: str) -> bool:
    a, b = _normalize(a), _normalize(b)
    return (_is_tinyint_one(a) or "boolean" in a) and (_is_tinyint_one(b) or "boolean" in b)

def _is_enum_equiv(a: str, b: str) -> bool:
    a, b = _normalize(a), _normalize(b)
    enum_keywords = ["enum(", "varchar("]
    return (any(kw in a for kw in enum_keywords) and any(kw in b for kw in enum_keywords))

def types_equivalent(orm: str, db: str) -> bool:
    o, d = _normalize(orm), _normalize(db)

    # bool
    if _is_bool_equiv(o, d):
        return True

    # enum <-> varchar
    if _is_enum_equiv(o, d):
        return True

    # types numériques
    if _type_numeric_re.match(o) and _type_numeric_re.match(d):
        return True

    # varchar(N) strict
    if o.startswith("varchar(") and d.startswith("varchar("):
        return _varchar_len(o) == _varchar_len(d)

    # datetime <-> timestamp
    if (o.startswith("datetime") and d.startswith("timestamp")) or \
       (o.startswith("timestamp") and d.startswith("datetime")):
        return True

    return o == d


# ============================================================
# 🔧 Utils
# ============================================================
def _normalize_name(name: Optional[str]) -> str:
    return (name or "").lower().strip()

def _mask_url(url) -> str:
    try:
        pwd = url.password or ""
        return str(url).replace(pwd, "***") if pwd else str(url)
    except Exception:
        return str(url)


# ============================================================
# 🔧 Backend loader
# ============================================================
def load_backend(quiet=False):
    try:
        from backend.db import engine, Base
        if not quiet:
            if dotenv_used:
                print(f"🔎 Variables chargées depuis : {dotenv_used}")
            print(f"✅ Connexion DB : {_mask_url(engine.url)}")
        return engine, Base
    except Exception as e:
        print(f"{RED}💥 Impossible de charger backend.db : {e}{RESET}")
        sys.exit(1)


# ============================================================
# 🔧 Chargement des modèles
# ============================================================
def load_models(quiet=False):
    try:
        importlib.import_module("backend.models")
        if not quiet:
            print(f"{GREEN}✅ Modèles chargés via backend.models/__init__.py{RESET}")
    except Exception as e:
        print(f"{RED}💥 Erreur import backend.models : {e}{RESET}")
        sys.exit(1)


# ============================================================
# 🔍 Comparaisons
# ============================================================
def compare_columns(table_name, insp, model_table):
    try:
        db_cols = {c["name"]: c for c in insp.get_columns(table_name)}
    except SQLAlchemyError as e:
        return [], [], [("!error", "inspect", str(e))]

    model_cols = {c.name: c for c in model_table.columns}

    missing = [c for c in model_cols if c not in db_cols]
    extra = [c for c in db_cols if c not in model_cols]

    diffs = []
    for name, col in model_cols.items():
        if name in db_cols:
            orm_t, db_t = str(col.type), str(db_cols[name]["type"])
            if not types_equivalent(orm_t, db_t):
                diffs.append((name, orm_t, db_t))

    return missing, extra, diffs


def _uc_sig_from_model(table):
    sigs = set()
    for c in table.constraints:
        if isinstance(c, UniqueConstraint):
            cols = tuple(col.name for col in c.columns)
            sigs.add((cols, _normalize_name(c.name)))
    return sigs

def _uc_sig_from_db(insp, table_name):
    sigs = set()
    for uc in insp.get_unique_constraints(table_name):
        cols = tuple(uc.get("column_names") or [])
        sigs.add((cols, _normalize_name(uc.get("name"))))
    return sigs

def compare_uniques(table_name, insp, model_table):
    orm = _uc_sig_from_model(model_table)
    db = _uc_sig_from_db(insp, table_name)

    orm_cols = {cols for cols, _ in orm}
    db_cols = {cols for cols, _ in db}

    missing = sorted(list(orm_cols - db_cols))
    extra = sorted(list(db_cols - orm_cols))

    mismatches = []
    for cols in (orm_cols & db_cols):
        orm_names = {name for c, name in orm if c == cols and name}
        db_names = {name for c, name in db if c == cols and name}
        if orm_names != db_names:
            mismatches.append({"columns": cols, "orm": sorted(orm_names), "db": sorted(db_names)})
    return missing, extra, mismatches


def _idx_sig_from_model(table):
    sigs = set()
    for idx in table.indexes:
        if isinstance(idx, Index) and not idx.unique:
            cols = tuple(col.name for col in idx.columns)
            sigs.add((cols, _normalize_name(idx.name)))
    return sigs

def _idx_sig_from_db(insp, table_name):
    sigs = set()
    for idx in insp.get_indexes(table_name):
        if not idx.get("unique"):
            cols = tuple(idx.get("column_names") or [])
            sigs.add((cols, _normalize_name(idx.get("name"))))
    return sigs

def compare_indexes(table_name, insp, model_table):
    orm = _idx_sig_from_model(model_table)
    db = _idx_sig_from_db(insp, table_name)

    orm_cols = {cols for cols, _ in orm}
    db_cols = {cols for cols, _ in db}

    missing = sorted(list(orm_cols - db_cols))
    extra = sorted(list(db_cols - orm_cols))

    mismatches = []
    for cols in (orm_cols & db_cols):
        orm_names = {name for c, name in orm if c == cols and name}
        db_names = {name for c, name in db if c == cols and name}
        if orm_names != db_names:
            mismatches.append({"columns": cols, "orm": sorted(orm_names), "db": sorted(db_names)})
    return missing, extra, mismatches


# ============================================================
# 🚀 Main
# ============================================================
def main(export_json=False, quiet=False):
    engine, Base = load_backend(quiet)
    load_models(quiet)

    insp = inspect(engine)

    db_tables = set(insp.get_table_names())
    model_tables = set(Base.metadata.tables.keys())

    ignored = {"alembic_version"}
    extra_tables = (db_tables - model_tables) - ignored

    if not quiet:
        print(f"\n{BOLD}{CYAN}🧠 Audit Schéma SQLAlchemy ↔ MySQL{RESET}")
        print("=" * 70)

    missing_tables = model_tables - db_tables

    if not quiet:
        if missing_tables:
            print(f"{RED}❌ Tables manquantes : {sorted(missing_tables)}{RESET}")
        else:
            print(f"{GREEN}✅ Toutes les tables ORM sont présentes.{RESET}")

        if extra_tables:
            print(f"{YELLOW}⚠️ Tables surprises : {sorted(extra_tables)}{RESET}")

    total = len(model_tables)
    ok_count = 0
    diff_count = 0

    full_report = {}

    for table in sorted(model_tables):
        report = {
            "columns_missing": [],
            "columns_extra": [],
            "type_diffs": [],
            "uniques_missing": [],
            "uniques_extra": [],
            "uniques_name_mismatch": [],
            "indexes_missing": [],
            "indexes_extra": [],
            "indexes_name_mismatch": [],
            "status": "unknown",
        }

        if table not in db_tables:
            report["status"] = "absent_in_db"
            full_report[table] = report
            continue

        model_table = Base.metadata.tables[table]

        # Colonnes
        miss, extra, types = compare_columns(table, insp, model_table)
        report["columns_missing"] = miss
        report["columns_extra"] = extra
        report["type_diffs"] = [{"column": c, "orm": o, "db": d} for (c, o, d) in types]

        # Uniques
        u_miss, u_extra, u_misname = compare_uniques(table, insp, model_table)
        report["uniques_missing"] = [list(x) for x in u_miss]
        report["uniques_extra"] = [list(x) for x in u_extra]
        report["uniques_name_mismatch"] = u_misname

        # Index
        i_miss, i_extra, i_misname = compare_indexes(table, insp, model_table)
        report["indexes_missing"] = [list(x) for x in i_miss]
        report["indexes_extra"] = [list(x) for x in i_extra]
        report["indexes_name_mismatch"] = i_misname

        has_issue = any([miss, extra, types, u_miss, u_extra, i_miss, i_extra])

        if has_issue:
            diff_count += 1
            report["status"] = "divergent"
            if not quiet:
                print(f"{YELLOW}⚠️ Divergences dans {table}:{RESET}")
                if miss:
                    print(f"   ➕ Colonnes manquantes : {miss}")
                if extra:
                    print(f"   ➖ Colonnes en trop : {extra}")
                for diff in report["type_diffs"]:
                    print(f"   🔄 {diff['column']}: ORM={diff['orm']} ≠ DB={diff['db']}")
                if u_miss:
                    print(f"   🔐 Uniques manquantes : {u_miss}")
                if u_extra:
                    print(f"   🔐 Uniques en trop : {u_extra}")
                if i_miss:
                    print(f"   📇 Index manquants : {i_miss}")
                if i_extra:
                    print(f"   📇 Index en trop : {i_extra}")
        else:
            ok_count += 1
            report["status"] = "ok"
            if not quiet:
                print(f"{GREEN}✅ {table} : conforme{RESET}")

        full_report[table] = report

    score = round((ok_count / total) * 100, 1) if total else 0.0
    color = GREEN if score >= 99.9 else (YELLOW if score >= 75 else RED)

    if not quiet:
        print(f"\n{BOLD}{color}💡 SCORE GLOBAL : {score}%{RESET}\n")

    # Export JSON
    if export_json:
        out = os.path.join(PROJECT_ROOT, "schema_validation_report.json")
        try:
            payload = {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "db_url": _mask_url(engine.url),
                "dotenv": dotenv_used,
                "health_score": score,
                "tables_total": total,
                "tables_conform": ok_count,
                "tables_divergent": diff_count,
                "missing_tables": sorted(list(missing_tables)),
                "extra_tables": sorted(list(extra_tables)),
                "details": full_report,
            }
            with open(out, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)

            if not quiet:
                print(f"{CYAN}📝 Rapport JSON écrit : {out}{RESET}")
        except Exception as e:
            print(f"{RED}💥 Export JSON impossible : {e}{RESET}")

    return 0 if score >= 99.9 and not missing_tables else 1


# ============================================================
# 🧪 CLI
# ============================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit schéma SQLAlchemy ↔ MySQL")
    parser.add_argument("--export-json", action="store_true")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()

    sys.exit(main(export_json=args.export_json, quiet=args.quiet))
