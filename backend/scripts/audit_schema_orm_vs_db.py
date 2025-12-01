#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Audit ORM vs DB — version FIXÉE
N'utilise plus backend.db (qui écrase DATABASE_URL)
Charge uniquement Base depuis backend.core.database
"""

import os
import sys
from sqlalchemy import create_engine, inspect
from sqlalchemy.engine.url import make_url

# Assurer l'import des modèles mais SANS charger backend.db
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# NE SURTOUT PAS IMPORTER backend.db
from backend.core.database import Base
from backend import models  # charge les modèles sans engine parasite


def main() -> int:
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("❌ DATABASE_URL manquant dans l'environnement.")
        return 1

    url = make_url(db_url)
    print(f"🔗 Audit sur DB : {url.database} @ {url.host}:{url.port}")

    engine = create_engine(db_url, future=True)
    inspector = inspect(engine)

    orm_tables = {t.name for t in Base.metadata.sorted_tables}
    db_tables = set(inspector.get_table_names())

    missing = orm_tables - db_tables
    extra = db_tables - orm_tables

    print("\n📋 Tables ORM :", sorted(orm_tables))
    print("📋 Tables DB  :", sorted(db_tables))

    if missing:
        print("\n❌ Manquantes en DB :", sorted(missing))
    if extra:
        print("\n⚠️ Présentes seulement en DB :", sorted(extra))

    print("\n🔍 Colonnes par table\n")

    for tname in sorted(orm_tables):
        orm_cols = {c.name for c in Base.metadata.tables[tname].columns}

        if tname not in db_tables:
            print(f"❌ {tname} absente en DB")
            continue

        db_cols = {c["name"] for c in inspector.get_columns(tname)}

        missing_cols = orm_cols - db_cols
        extra_cols = db_cols - orm_cols

        print(f"▶ {tname}")
        print("   ORM :", sorted(orm_cols))
        print("   DB  :", sorted(db_cols))

        if missing_cols:
            print("   ❌ Manquantes :", sorted(missing_cols))
        if extra_cols:
            print("   ⚠️ En trop :", sorted(extra_cols))
        if not missing_cols and not extra_cols:
            print("   ✅ OK")
        print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
