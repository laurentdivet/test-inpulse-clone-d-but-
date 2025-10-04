"""
Vérification complète du schéma SQLAlchemy ↔ MySQL
Inspiré du comportement de validation interne d’Inpulse.ai.
Avec option --export-json pour pipeline CI/CD.
"""

import os
import sys
import json
from datetime import datetime
import argparse
import importlib
import pkgutil
from sqlalchemy import inspect, Table
from sqlalchemy.dialects import mysql

# === 🩹 Patch SQLAlchemy pour éviter les erreurs de redéfinition ===
# Cela autorise les modèles à redéclarer des tables existantes sans lever d’erreur
_original_new = Table.__new__
def _patched_new(cls, *args, **kwargs):
    kwargs.setdefault("extend_existing", True)
    return _original_new(cls, *args, **kwargs)
Table.__new__ = _patched_new


# === 🔧 Configuration du chemin pour exécution depuis n’importe où ===
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(CURRENT_DIR)
if BACKEND_DIR not in sys.path:
    sys.path.append(BACKEND_DIR)

# ✅ Import du moteur et du Base centralisés
from db import engine, Base

# ✅ Chargement dynamique et sûr de tous les modèles (sans doublons)
models_package = "backend.models"
package = importlib.import_module(models_package)
for _, module_name, _ in pkgutil.iter_modules(package.__path__):
    full_name = f"{models_package}.{module_name}"
    if full_name not in sys.modules:
        try:
            importlib.import_module(full_name)
        except Exception as e:
            print(f"⚠️  Erreur lors du chargement de {full_name} : {e}")


# === Couleurs terminal ===
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"


# === Fonctions de comparaison ===
def compare_columns(table_name, insp, model_table):
    """Compare les colonnes ORM ↔ DB"""
    db_columns = {col["name"]: col for col in insp.get_columns(table_name)}
    model_columns = {col.name: col for col in model_table.columns}

    missing_in_db = [c for c in model_columns if c not in db_columns]
    extra_in_db = [c for c in db_columns if c not in model_columns]

    type_differences = []
    for name, col in model_columns.items():
        if name in db_columns:
            db_type = str(db_columns[name]["type"])
            orm_type = str(col.type)
            if db_type != orm_type:
                type_differences.append((name, orm_type, db_type))

    return missing_in_db, extra_in_db, type_differences


def compare_indexes(table_name, insp, model_table):
    """Compare les index ORM ↔ DB"""
    db_indexes = {idx["name"]: idx for idx in insp.get_indexes(table_name)}
    model_indexes = {
        idx.name or f"idx_{'_'.join(col.name for col in idx.columns)}": idx
        for idx in model_table.indexes
    }

    extra_in_db = [i for i in db_indexes if i not in model_indexes]
    missing_in_db = [i for i in model_indexes if i not in db_indexes]
    return missing_in_db, extra_in_db


# === Fonction principale ===
def main(export_json=False):
    insp = inspect(engine)
    db_tables = set(insp.get_table_names())
    model_tables = set(Base.metadata.tables.keys())

    print(f"\n{BOLD}{CYAN}🧠 Vérification du schéma SQLAlchemy ↔ MySQL{RESET}")
    print("=" * 75)

    missing_in_db = model_tables - db_tables
    extra_in_db = db_tables - model_tables

    total_tables = len(model_tables)
    conformes = 0
    divergentes = 0
    results = {}

    # === Vérification des tables ===
    if missing_in_db:
        print(f"{RED}❌ Tables manquantes en base :{RESET} {', '.join(sorted(missing_in_db))}")
    else:
        print(f"{GREEN}✅ Toutes les tables de tes modèles existent en base.{RESET}")

    if extra_in_db:
        print(f"{YELLOW}⚠️ Tables en base mais absentes du modèle :{RESET} {', '.join(sorted(extra_in_db))}")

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
            print(f"{YELLOW}⚠️  Table {table_name}:{RESET}")
            if missing_cols:
                print(f"   ➕ Colonnes manquantes : {missing_cols}")
            if extra_cols:
                print(f"   ➖ Colonnes en trop : {extra_cols}")
            if type_diff:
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

    # === Résumé KPI ===
    print("\n" + "=" * 75)
    print(f"{BOLD}{CYAN}📊 RÉSUMÉ DE VALIDATION DU SCHÉMA{RESET}")
    print("-" * 75)
    print(f"{GREEN}✅ Tables conformes : {conformes}/{total_tables}{RESET}")
    print(f"{YELLOW}⚠️ Tables divergentes : {divergentes}{RESET}")
    print(f"{RED}❌ Tables manquantes : {len(missing_in_db)}{RESET}")
    print(f"{YELLOW}🧩 Tables supplémentaires (non définies dans ORM) : {len(extra_in_db)}{RESET}")

    health_score = round((conformes / total_tables) * 100, 1) if total_tables else 0
    color = GREEN if health_score > 95 else YELLOW if health_score > 75 else RED
    print(f"\n{BOLD}{color}💡 SCORE GLOBAL DE COHÉRENCE : {health_score}%{RESET}")
    print("=" * 75)
    print("🏁 Vérification terminée.\n")

    # === Export JSON si demandé ===
    if export_json:
        export_dir = os.path.join(BACKEND_DIR, "exports")
        os.makedirs(export_dir, exist_ok=True)
        filename = f"schema_audit_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json"
        filepath = os.path.join(export_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "timestamp": datetime.now().isoformat(),
                    "health_score": health_score,
                    "summary": {
                        "total_tables": total_tables,
                        "conformes": conformes,
                        "divergentes": divergentes,
                        "missing": list(missing_in_db),
                        "extra": list(extra_in_db),
                    },
                    "details": results,
                },
                f,
                indent=2,
                ensure_ascii=False,
            )
        print(f"{CYAN}📁 Rapport exporté vers : {filepath}{RESET}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit du schéma SQLAlchemy ↔ MySQL (Inpulse.ai style)")
    parser.add_argument("--export-json", action="store_true", help="Exporte les résultats dans /exports/")
    args = parser.parse_args()
    main(export_json=args.export_json)
