#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Script : validate_schema.py  (v1.5-schema-stable ✅)
------------------------------------------------------------
🧠 Vérification complète du schéma SQLAlchemy ↔ MySQL
Adapté à l’architecture Délice’Go (fichiers models au singulier).

✅ Compare tables, colonnes, types, index ET contraintes uniques ORM ↔ DB
💾 Option --export-json pour CI/CD
🤫 Option --quiet pour sorties minimales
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
    load_dotenv(dotenv_backend)
    dotenv_used = dotenv_backend
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)
    dotenv_used = dotenv_root

# ============================================================
# 🩹 Patch SQLAlchemy : autoriser la redéclaration de tables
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
# 🧠 Normalisation des types MySQL ↔ ORM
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
    """Vérifie si les types sont des ENUM équivalents."""
    a, b = _normalize(a), _normalize(b)
    # SQLAlchemy peut représenter un ENUM comme VARCHAR dans l'introspection
    # Donc on accepte VARCHAR vs ENUM comme équivalents si c'est cohérent
    enum_keywords = ["enum(", "varchar("]
    return (any(kw in a for kw in enum_keywords) and any(kw in b for kw in enum_keywords))

def types_equivalent(orm: str, db: str) -> bool:
    """Détermine si deux types sont logiquement équivalents (tolérance MySQL)."""
    o, d = _normalize(orm), _normalize(db)
    if _is_bool_equiv(o, d):
        return True
    if _is_enum_equiv(o, d):
        return True
    if _type_numeric_re.match(o) and _type_numeric_re.match(d):
        return True
    if o.startswith("varchar(") and d.startswith("varchar("):
        return _varchar_len(o) == _varchar_len(d)
    if (o.startswith("datetime") and d.startswith("timestamp")) or (o.startswith("timestamp") and d.startswith("datetime")):
        return True
    return o == d

# ============================================================
# 🔧 Utilitaires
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
# 🔧 Import du backend (engine + Base)
# ============================================================
def load_backend(quiet: bool = False):
    try:
        from backend.db import engine, Base
        if not quiet:
            if dotenv_used:
                print(f"🔎 Variables d’environnement chargées depuis : {dotenv_used}")
            print(f"✅ Connexion à la base : {_mask_url(engine.url)}")
        return engine, Base
    except Exception as e:
        print(f"{RED}💥 Erreur lors du chargement du backend : {e}{RESET}")
        sys.exit(1)

# ============================================================
# 📚 Chargement des modèles
#   → on s’appuie sur backend.models/__init__.py (au singulier)
# ============================================================
def load_models(quiet: bool = False):
    try:
        importlib.import_module("backend.models")
        if not quiet:
            print(f"{GREEN}✅ Modèles ORM chargés via backend.models/__init__.py{RESET}")
    except Exception as e:
        print(f"{RED}💥 Impossible de charger backend.models : {e}{RESET}")
        sys.exit(1)

# ============================================================
# 🔍 Comparaisons ORM ↔ DB
# ============================================================
def compare_columns(table_name, insp, model_table) -> Tuple[List[str], List[str], List[Tuple[str, str, str]]]:
    try:
        db_cols = {c["name"]: c for c in insp.get_columns(table_name)}
    except SQLAlchemyError as e:
        return [], [], [("!error", "inspect", str(e))]
    model_cols = {c.name: c for c in model_table.columns}

    missing = [c for c in model_cols if c not in db_cols]
    extra = [c for c in db_cols if c not in model_cols]
    diffs: List[Tuple[str, str, str]] = []
    for name, col in model_cols.items():
        if name in db_cols:
            orm_type, db_type = str(col.type), str(db_cols[name]["type"])
            if not types_equivalent(orm_type, db_type):
                diffs.append((name, orm_type, db_type))
    return missing, extra, diffs

def _uc_sig_from_model(table) -> Set[Tuple[Tuple[str, ...], str]]:
    sigs = set()
    for c in table.constraints:
        if isinstance(c, UniqueConstraint):
            cols = tuple(col.name for col in c.columns)
            sigs.add((cols, _normalize_name(c.name)))
    return sigs

def _uc_sig_from_db(insp, table_name) -> Set[Tuple[Tuple[str, ...], str]]:
    sigs = set()
    for uc in insp.get_unique_constraints(table_name):
        cols = tuple(uc.get("column_names") or [])
        sigs.add((cols, _normalize_name(uc.get("name"))))
    return sigs

def compare_uniques(table_name, insp, model_table):
    orm = _uc_sig_from_model(model_table)
    db = _uc_sig_from_db(insp, table_name)

    # Comparaison par colonnes (l’ordre compte), indifférent au nom si None
    orm_by_cols = {cols for cols, _ in orm}
    db_by_cols = {cols for cols, _ in db}

    missing = sorted(list(orm_by_cols - db_by_cols))
    extra = sorted(list(db_by_cols - orm_by_cols))

    # Détection des divergences de nom pour les mêmes colonnes (non bloquant)
    name_mismatch = []
    for cols in (orm_by_cols & db_by_cols):
        orm_names = {name for c, name in orm if c == cols and name}
        db_names = {name for c, name in db if c == cols and name}
        if orm_names != db_names:
            name_mismatch.append({"columns": cols, "orm_names": sorted(orm_names), "db_names": sorted(db_names)})
    return missing, extra, name_mismatch

def _idx_sig_from_model(table) -> Set[Tuple[Tuple[str, ...], str]]:
    sigs = set()
    for idx in table.indexes:
        # On ne compare ici que les index non-uniques (les uniques sont traités via UniqueConstraint)
        if isinstance(idx, Index) and not idx.unique:
            cols = tuple(col.name for col in idx.columns)
            sigs.add((cols, _normalize_name(idx.name)))
    return sigs

def _idx_sig_from_db(insp, table_name) -> Set[Tuple[Tuple[str, ...], str]]:
    sigs = set()
    for idx in insp.get_indexes(table_name):
        if not idx.get("unique"):
            cols = tuple(idx.get("column_names") or [])
            sigs.add((cols, _normalize_name(idx.get("name"))))
    return sigs

def compare_indexes(table_name, insp, model_table):
    orm = _idx_sig_from_model(model_table)
    db = _idx_sig_from_db(insp, table_name)

    orm_by_cols = {cols for cols, _ in orm}
    db_by_cols = {cols for cols, _ in db}

    missing = sorted(list(orm_by_cols - db_by_cols))
    extra = sorted(list(db_by_cols - orm_by_cols))

    # Nom différent pour les mêmes colonnes (non bloquant)
    name_mismatch = []
    for cols in (orm_by_cols & db_by_cols):
        orm_names = {name for c, name in orm if c == cols and name}
        db_names = {name for c, name in db if c == cols and name}
        if orm_names != db_names:
            name_mismatch.append({"columns": cols, "orm_names": sorted(orm_names), "db_names": sorted(db_names)})
    return missing, extra, name_mismatch

# ============================================================
# 🚀 Fonction principale
# ============================================================
def main(export_json: bool = False, quiet: bool = False) -> int:
    engine, Base = load_backend(quiet)
    load_models(quiet)
    insp = inspect(engine)

    db_tables = set(insp.get_table_names())
    model_tables = set(Base.metadata.tables.keys())
    IGNORED_EXTRA = {"alembic_version"}
    effective_extra = (db_tables - model_tables) - IGNORED_EXTRA

    if not quiet:
        print(f"\n{BOLD}{CYAN}🧠 Vérification du schéma SQLAlchemy ↔ MySQL{RESET}")
        print("=" * 75)

    missing_in_db = model_tables - db_tables
    total_tables = len(model_tables)
    conformes = 0
    divergentes = 0

    if not quiet:
        if missing_in_db:
            print(f"{RED}❌ Tables manquantes : {', '.join(sorted(missing_in_db))}{RESET}")
        else:
            print(f"{GREEN}✅ Toutes les tables ORM sont présentes en base.{RESET}")
        if effective_extra:
            print(f"{YELLOW}⚠️ Tables supplémentaires en base : {', '.join(sorted(effective_extra))}{RESET}")

    tables_report: Dict[str, Any] = {}

    for table_name in sorted(model_tables):
        table_result = {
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

        if table_name not in db_tables:
            table_result["status"] = "absent_in_db"
            tables_report[table_name] = table_result
            continue

        model_table = Base.metadata.tables[table_name]

        # Colonnes / Types
        missing_cols, extra_cols, type_diff = compare_columns(table_name, insp, model_table)
        table_result["columns_missing"] = missing_cols
        table_result["columns_extra"] = extra_cols
        table_result["type_diffs"] = [{"column": c, "orm": o, "db": d} for (c, o, d) in type_diff]

        # Uniques
        u_miss, u_extra, u_mismatch = compare_uniques(table_name, insp, model_table)
        table_result["uniques_missing"] = [list(cols) for cols in u_miss]
        table_result["uniques_extra"] = [list(cols) for cols in u_extra]
        table_result["uniques_name_mismatch"] = u_mismatch

        # Index
        i_miss, i_extra, i_mismatch = compare_indexes(table_name, insp, model_table)
        table_result["indexes_missing"] = [list(cols) for cols in i_miss]
        table_result["indexes_extra"] = [list(cols) for cols in i_extra]
        table_result["indexes_name_mismatch"] = i_mismatch

        has_issue = any([
            missing_cols, extra_cols, type_diff,
            u_miss, u_extra,
            i_miss, i_extra
        ])

        if has_issue:
            divergentes += 1
            table_result["status"] = "divergent"
            if not quiet:
                print(f"{YELLOW}⚠️ Table {table_name}:{RESET}")
                if missing_cols:
                    print(f"   ➕ Colonnes manquantes : {missing_cols}")
                if extra_cols:
                    print(f"   ➖ Colonnes en trop : {extra_cols}")
                for diff in table_result["type_diffs"]:
                    print(f"   🔄 Type diff {diff['column']}: ORM={diff['orm']} vs DB={diff['db']}")
                if u_miss:
                    print(f"   🔐 Uniques manquantes (cols) : {u_miss}")
                if u_extra:
                    print(f"   🔐 Uniques en trop (cols) : {u_extra}")
                if i_miss:
                    print(f"   📇 Index manquants (cols) : {i_miss}")
                if i_extra:
                    print(f"   📇 Index en trop (cols) : {i_extra}")
        else:
            conformes += 1
            table_result["status"] = "ok"
            if not quiet:
                print(f"{GREEN}✅ Table {table_name} : conforme{RESET}")

        tables_report[table_name] = table_result

    health_score = round((conformes / total_tables) * 100, 1) if total_tables else 0.0
    color = GREEN if health_score >= 99.9 else (YELLOW if health_score > 75 else RED)
    if not quiet:
        print(f"\n{BOLD}{color}💡 SCORE GLOBAL DE COHÉRENCE : {health_score}%{RESET}\n")

    # Export JSON (CI/CD)
    if export_json:
        try:
            from backend.db import engine
            payload = {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "db_url": _mask_url(engine.url),
                "dotenv": dotenv_used,
                "health_score": health_score,
                "tables_total": total_tables,
                "tables_conform": conformes,
                "tables_divergent": divergentes,
                "missing_tables": sorted(list(missing_in_db)),
                "extra_tables": sorted(list(effective_extra)),
                "details": tables_report,
            }
            out_path = os.path.join(PROJECT_ROOT, "schema_validation_report.json")
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
            if not quiet:
                print(f"{CYAN}📝 Rapport JSON écrit : {out_path}{RESET}")
        except Exception as e:
            if not quiet:
                print(f"{RED}💥 Échec export JSON : {e}{RESET}")

    return 0 if health_score >= 99.9 and not missing_in_db else 1

# ============================================================
# 🧪 CLI
# ============================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit/Validation du schéma SQLAlchemy ↔ MySQL (Délice’Go style)")
    parser.add_argument("--export-json", action="store_true", help="Exporte les résultats JSON (schema_validation_report.json)")
    parser.add_argument("--quiet", action="store_true", help="Sorties minimales (CI/CD)")
    args = parser.parse_args()
    sys.exit(main(export_json=args.export_json, quiet=args.quiet))
