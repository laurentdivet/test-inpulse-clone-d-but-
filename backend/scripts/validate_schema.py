#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Script : validate_schema.py  (v1.3-schema-stable)
------------------------------------------------------------
🧠 Vérification complète du schéma SQLAlchemy ↔ MySQL
Inspiré du comportement de validation interne d’Inpulse.ai.

✅ Compare tables, colonnes, index ET contraintes uniques ORM ↔ DB
💾 Option --export-json pour CI/CD
🤫 Option --quiet pour sorties minimales

Usage :
    PYTHONPATH=. python3 backend/scripts/validate_schema.py
    PYTHONPATH=. python3 backend/scripts/validate_schema.py --export-json
    PYTHONPATH=. python3 backend/scripts/validate_schema.py --quiet --export-json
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

def types_equivalent(orm: str, db: str) -> bool:
    """Détermine si deux types sont logiquement équivalents (tolérance MySQL)."""
    o, d = _normalize(orm), _normalize(db)
    if _is_bool_equiv(o, d):
        return True
    if _type_numeric_re.match(o) and _type_numeric_re.match(d):
        return True
    if o.startswith("varchar(") and d.startswith("varchar("):
        return _varchar_len(o) == _varchar_len(d)
    if (o.startswith("datetime") and d.startswith("timestamp")) or (o.startswith("timestamp") and d.startswith("datetime")):
        return True
    return o == d

# ============================================================
# 🔧 Import du backend
# ============================================================
def load_backend(quiet: bool = False):
    try:
        from backend.db import engine, Base
        if not quiet:
            if dotenv_used:
                print(f"🔎 Variables d’environnement chargées depuis : {dotenv_used}")
            # 1ère ligne : URL brute (utile en local)
            print(f"✅ Connexion à la base réussie : {engine.url}")
            # 2ème ligne : URL masquée (utile en CI/logs partagés)
            safe_url = str(engine.url).replace(engine.url.password or "", "***") if getattr(engine.url, "password", None) else str(engine.url)
            print(f"✅ Connexion à la base réussie : {safe_url}")
        return engine, Base
    except Exception as e:
        print(f"{RED}💥 Erreur lors du chargement du backend : {e}{RESET}")
        sys.exit(1)

# ============================================================
# 📚 Chargement dynamique des modèles
# ============================================================
def load_models(quiet: bool = False):
    MODELS_PACKAGE = "backend.models"
    try:
        package = importlib.import_module(MODELS_PACKAGE)
    except ImportError as e:
        print(f"{RED}💥 Impossible de charger {MODELS_PACKAGE} : {e}{RESET}")
        sys.exit(1)

    for _, module_name, _ in pkgutil.iter_modules(package.__path__):
        full_name = f"{MODELS_PACKAGE}.{module_name}"
        try:
            importlib.import_module(full_name)
        except Exception as e:
            if not quiet:
                print(f"{YELLOW}⚠️  Erreur import modèle {full_name} : {e}{RESET}")

# ============================================================
# 🔍 Utilitaires Index / FK
# ============================================================
def _normalize_name(name: Optional[str]) -> str:
    return (name or "").lower().strip()

def _normalize_index_name(name: str) -> Optional[str]:
    """
    Ignore certains patrons susceptibles d'être des artefacts FK / auto-index.
    (Nous conservons une détection FK plus robuste fondée sur les colonnes, voir ci-dessous.)
    """
    if not name:
        return None
    n = name.lower().strip()
    if n.startswith("fk_") or "foreign" in n:
        return None
    return n

def _tuple_startswith(t: Tuple[str, ...], prefix: Tuple[str, ...]) -> bool:
    return len(prefix) <= len(t) and t[:len(prefix)] == prefix

def _db_index_map(insp, table_name: str) -> Dict[str, Tuple[str, ...]]:
    """
    Renvoie {index_name -> tuple(columns)} pour la table.
    """
    mapping: Dict[str, Tuple[str, ...]] = {}
    try:
        for idx in insp.get_indexes(table_name):
            name = _normalize_name(idx.get("name"))
            cols = tuple((_normalize_name(c) for c in (idx.get("column_names") or [])))
            if name:
                mapping[name] = cols
    except SQLAlchemyError:
        pass
    return mapping

def _fk_column_tuples(insp, table_name: str) -> List[Tuple[str, ...]]:
    """
    Renvoie la liste des tuples de colonnes contraintes par les FKs de la table.
    """
    tuples: List[Tuple[str, ...]] = []
    try:
        for fk in insp.get_foreign_keys(table_name):
            cols = tuple(_normalize_name(c) for c in (fk.get("constrained_columns") or []))
            if cols:
                tuples.append(cols)
    except SQLAlchemyError:
        pass
    return tuples

def _fk_supported_index_names(insp, table_name: str) -> Set[str]:
    """
    Détermine les noms d’index qui supportent (ou peuvent supporter) une FK MySQL.
    Règle MySQL : un index dont le préfixe de colonnes == colonnes de la FK est valide.
    """
    idx_map = _db_index_map(insp, table_name)  # name -> columns tuple
    fk_tuples = _fk_column_tuples(insp, table_name)
    supporting: Set[str] = set()

    # Aussi prendre en compte le nom de la contrainte FK elle-même (si MySQL réutilise ce nom)
    fk_names: Set[str] = set()
    try:
        for fk in insp.get_foreign_keys(table_name):
            n = _normalize_name(fk.get("name"))
            if n:
                fk_names.add(n)
    except SQLAlchemyError:
        pass

    for name, cols in idx_map.items():
        # Si l’index porte le même nom qu’une FK, on l’ignore
        if name in fk_names:
            supporting.add(name)
            continue
        # Si la structure de colonnes commence par celles d’une FK, c’est un support valide
        for fk_cols in fk_tuples:
            if _tuple_startswith(cols, fk_cols):
                supporting.add(name)
                break
    return supporting

# ============================================================
# 🔍 Comparaisons ORM ↔ DB
#   (index normaux + contraintes uniques, sans faux positifs)
# ============================================================
def compare_columns(table_name, insp, model_table) -> Tuple[List[str], List[str], List[Tuple[str, str, str]]]:
    try:
        db_cols = {c["name"]: c for c in insp.get_columns(table_name)}
    except SQLAlchemyError as e:
        print(f"{RED}💥 Lecture colonnes échouée pour {table_name}: {e}{RESET}")
        return [], [], []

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

def _orm_expected_index_like_names(model_table: Table) -> set[str]:
    """
    Agrège les noms attendus côté ORM :
      - Index explicitement déclarés (Index)
      - Contraintes uniques (UniqueConstraint)
    """
    expected: set[str] = set()
    # Index classiques
    for idx in model_table.indexes:
        if isinstance(idx, Index):
            if idx.name:
                expected.add(_normalize_name(idx.name))
            else:
                cols = "_".join(col.name for col in idx.columns)
                expected.add(_normalize_name(f"idx_{cols}"))
    # Unique constraints
    for c in model_table.constraints:
        if isinstance(c, UniqueConstraint):
            if c.name:
                expected.add(_normalize_name(c.name))
            else:
                cols = "_".join(col.name for col in c.columns)
                expected.add(_normalize_name(f"uq_{cols}"))
    return expected

def _db_existing_index_like_names(insp, table_name: str) -> set[str]:
    """
    Agrège les noms existants côté DB :
      - Index (STATISTICS)
      - Contraintes uniques (inspector.get_unique_constraints)
    """
    names: set[str] = set()
    try:
        # Index non-uniques/uniques (MySQL renvoie tous via STATISTICS)
        for idx in insp.get_indexes(table_name):
            names.add(_normalize_name(idx.get("name")))
    except SQLAlchemyError:
        pass

    # Unique constraints explicitement nommées (si supporté)
    try:
        for uc in insp.get_unique_constraints(table_name):
            names.add(_normalize_name(uc.get("name")))
    except Exception:
        pass

    return names

def compare_indexes(table_name, insp, model_table) -> Tuple[List[str], List[str]]:
    """
    Compare les noms d’index ET de unique constraints (ORM ↔ DB).
    Réduit fortement les faux positifs :
      - Ignore les index/contraintes FK (détection robuste via colonnes de FK)
      - Ignore certaines formes ('fk_*', 'foreign'...) au nommage
      - Ignore les uniques 'uq_*' supplémentaires quand une UniqueConstraint ORM existe
    """
    try:
        db_raw = _db_existing_index_like_names(insp, table_name)
    except SQLAlchemyError as e:
        print(f"{RED}💥 Lecture index échouée pour {table_name}: {e}{RESET}")
        return [], []

    # Normalise/filtre basique
    db_names = {n for n in (_normalize_index_name(x) for x in db_raw) if n}

    # Attendus côté ORM
    orm_expected_raw = _orm_expected_index_like_names(model_table)
    orm_expected = {n for n in (_normalize_index_name(x) for x in orm_expected_raw) if n}

    missing_in_db = sorted(orm_expected - db_names)
    extra_in_db = sorted(db_names - orm_expected)

    # Heuristique : retirer les uniques 'uq_*' si une UniqueConstraint ORM existe déjà
    if extra_in_db:
        has_orm_unique = any(isinstance(c, UniqueConstraint) for c in model_table.constraints)
        if has_orm_unique:
            extra_in_db = [n for n in extra_in_db if not n.startswith("uq_")]

    # ✅ Filtrage robuste : ignorer les index qui supportent une FK (colonnes)
    if extra_in_db:
        fk_support = _fk_supported_index_names(insp, table_name)
        extra_in_db = [n for n in extra_in_db if n not in fk_support]

    return missing_in_db, extra_in_db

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
    conformes = divergentes = 0
    results: Dict[str, Any] = {}

    if not quiet:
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
            if not quiet:
                print(f"{YELLOW}⚠️ Table {table_name}:{RESET}")
                if missing_cols:
                    print(f"   ➕ Colonnes manquantes : {missing_cols}")
                if extra_cols:
                    print(f"   ➖ Colonnes en trop : {extra_cols}")
                for col, orm_t, db_t in type_diff:
                    print(f"   🔄 {col}: ORM={orm_t} vs DB={db_t}")
                if missing_idx:
                    print(f"   📌 Index/uniques manquants : {missing_idx}")
                if extra_idx:
                    print(f"   🧹 Index/uniques en trop : {extra_idx}")
        else:
            conformes += 1
            if not quiet:
                print(f"{GREEN}✅ Table {table_name} : conforme{RESET}")

        results[table_name] = table_result

    health_score = round((conformes / total_tables) * 100, 1) if total_tables else 0
    exit_code = 0 if health_score >= 99.9 and not missing_in_db else 1

    if not quiet:
        print("\n" + "=" * 75)
        print(f"{BOLD}{CYAN}📊 RÉSUMÉ DE VALIDATION DU SCHÉMA{RESET}")
        print("-" * 75)
        print(f"{GREEN}✅ Tables conformes : {conformes}/{total_tables}{RESET}")
        print(f"{YELLOW}⚠️ Tables divergentes : {divergentes}{RESET}")
        print(f"{RED}❌ Tables manquantes : {len(missing_in_db)}{RESET}")
        print(f"{YELLOW}🧩 Tables supplémentaires : {len(effective_extra)}{RESET}")
        color = GREEN if exit_code == 0 else (YELLOW if health_score > 75 else RED)
        print(f"\n{BOLD}{color}💡 SCORE GLOBAL DE COHÉRENCE : {health_score}%{RESET}")
        print("=" * 75)
        print("🏁 Vérification terminée.\n")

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
            if not quiet:
                print(f"{CYAN}📁 Rapport exporté : {filepath}{RESET}")
        except Exception as e:
            print(f"{RED}💥 Erreur export JSON : {e}{RESET}")
            exit_code = 1

    return exit_code

# ============================================================
# 🧪 CLI
# ============================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit/Validation du schéma SQLAlchemy ↔ MySQL (Inpulse-AI Clone style)")
    parser.add_argument("--export-json", action="store_true", help="Exporte les résultats dans backend/exports/")
    parser.add_argument("--quiet", action="store_true", help="Sorties minimales (utile CI/CD)")
    args = parser.parse_args()
    sys.exit(main(export_json=args.export_json, quiet=args.quiet))
