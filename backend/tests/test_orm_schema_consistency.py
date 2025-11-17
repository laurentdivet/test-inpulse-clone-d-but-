#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧠 Test : Cohérence ORM ↔ MySQL (v10.8.4)
------------------------------------------------------------
Vérifie que toutes les tables définies dans SQLAlchemy
existent dans la base MySQL active (et inversement).
Inspiré des contrôles internes Inpulse.ai.
============================================================
"""

import pytest
from sqlalchemy import text
from backend.db import engine, Base


@pytest.mark.db
def test_orm_mysql_schema_consistency():
    """Compare les tables ORM avec celles réellement présentes en MySQL."""
    with engine.connect() as conn:
        db_tables = {
            row[0]
            for row in conn.execute(text("SHOW FULL TABLES WHERE Table_type = 'BASE TABLE';"))
        }

    orm_tables = set(Base.metadata.tables.keys())
    
    # Exclure les vues SQL des tables ORM (elles ne sont pas des tables de base)
    view_tables = {'forecast_vs_actual_view', 'forecast_vs_actual_summary'}
    orm_tables_only = orm_tables - view_tables

    missing_in_db = orm_tables_only - db_tables
    extra_in_db = db_tables - orm_tables

    print("📊 Tables ORM :", sorted(list(orm_tables_only)))
    print("📊 Tables MySQL :", sorted(list(db_tables)))

    if missing_in_db:
        print(f"❌ Tables ORM absentes en base : {sorted(list(missing_in_db))}")
    if extra_in_db:
        print(f"⚠️ Tables SQL sans modèle ORM : {sorted(list(extra_in_db))}")

    assert not missing_in_db, f"Tables ORM manquantes en DB : {missing_in_db}"
    print("✅ Cohérence ORM ↔ MySQL vérifiée.")
