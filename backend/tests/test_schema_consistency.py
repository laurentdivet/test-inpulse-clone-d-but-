#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test 3️⃣ : Vérification ORM ↔ MySQL
------------------------------------------------------------
S'assure que toutes les tables définies dans SQLAlchemy
existent bien dans la base MySQL et que le schéma est aligné.
"""

from backend.db import Base
from sqlalchemy import text


def test_all_orm_tables_exist(db_session):
    # Liste les tables ORM
    orm_tables = Base.metadata.tables.keys()

    # Récupère les tables réelles depuis MySQL
    mysql_tables = [
        row[0]
        for row in db_session.execute(text("SHOW TABLES")).fetchall()
    ]

    missing = [t for t in orm_tables if t not in mysql_tables]
    assert not missing, f"Tables ORM manquantes en base : {missing}"


def test_all_mysql_tables_have_primary_key(db_session):
    """Vérifie que chaque table a une clé primaire définie (exclut les vues)."""
    tables = [
        row[0]
        for row in db_session.execute(text("SHOW TABLES")).fetchall()
    ]

    # Récupérer les vues pour les exclure
    views = [
        row[0]
        for row in db_session.execute(text("SHOW FULL TABLES WHERE Table_type = 'VIEW'")).fetchall()
    ]

    for t in tables:
        if t in views:
            continue  # Les vues n'ont pas de clés primaires
            
        res = db_session.execute(text(f"SHOW KEYS FROM {t} WHERE Key_name = 'PRIMARY'")).fetchall()
        assert len(res) > 0, f"La table '{t}' n'a pas de clé primaire !"
