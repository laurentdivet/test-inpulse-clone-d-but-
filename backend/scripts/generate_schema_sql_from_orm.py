#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Génération d'un schéma SQL depuis l'ORM (Base.metadata)
-------------------------------------------------------
Produit un fichier .sql avec les CREATE TABLE pour toutes
les tables connues de l'ORM, en utilisant le dialecte MySQL.

Usage :
    ENVIRONMENT=test DATABASE_URL=... PYTHONPATH=. \
        python backend/scripts/generate_schema_sql_from_orm.py schema_orm_inpulse_test.sql
"""

import os
import sys
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.schema import CreateTable
from sqlalchemy.engine.url import make_url

# Assurer import backend
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

from backend.db import Base
from backend import models  # noqa: F401


def main(output_path: str) -> int:
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("❌ DATABASE_URL manquant dans l'environnement.")
        return 1

    url = make_url(db_url)
    print(f"🔗 Utilisation du dialecte MySQL via : {url.drivername}://{url.username}@{url.host}/{url.database}")

    engine = create_engine(db_url, future=True)

    out_file = Path(output_path).resolve()
    out_file.parent.mkdir(parents=True, exist_ok=True)

    print(f"📜 Génération du schéma dans : {out_file}")

    with out_file.open("w", encoding="utf-8") as f:
        f.write("-- Schéma généré depuis l'ORM Délice'Go / Inpulse-AI Clone\n")
        f.write(f"-- Base cible : {url.database}\n\n")

        for table in Base.metadata.sorted_tables:
            ddl = str(CreateTable(table).compile(engine))
            f.write(f"-- Table `{table.name}`\n")
            f.write(ddl)
            f.write(";\n\n")

    print("✅ Schéma ORM généré avec succès.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage : generate_schema_sql_from_orm.py <output.sql>")
        raise SystemExit(1)
    raise SystemExit(main(sys.argv[1]))
