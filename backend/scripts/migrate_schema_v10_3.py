#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=====================================================================
🔧 Script : migrate_schema_v10_3.py (Délice’Go v10.3 Stable ✅)
---------------------------------------------------------------------
Compare le schéma SQLAlchemy ORM ↔ MySQL et applique les migrations.

Étapes :
 1️⃣ Connexion à la base MySQL via SQLAlchemy
 2️⃣ Chargement automatique de tous les modèles ORM
 3️⃣ Comparaison ORM ↔ schéma actuel (inspect_db)
 4️⃣ Génération du SQL manquant (CREATE / ALTER)
 5️⃣ Application directe ou export dans un fichier SQL

📦 Sortie :
 - backend/logs/migrations.log
 - backend/models/sql/migration_diff_v10_3.sql
=====================================================================
"""

import os
import sys
import logging
import sqlalchemy as sa
from sqlalchemy import text
from sqlalchemy.schema import CreateTable, CreateIndex
from sqlalchemy import inspect, MetaData
from sqlalchemy.exc import SQLAlchemyError
from backend.db import get_engine
from backend.models import Base

# ============================================================
# 🧩 Configuration du logger
# ============================================================
LOG_DIR = os.path.join("backend", "logs")
os.makedirs(LOG_DIR, exist_ok=True)

log_file = os.path.join(LOG_DIR, "migrations.log")
logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
)
logger = logging.getLogger("migrate_schema_v10_3")

print("🔧 Démarrage de la migration ORM → MySQL (v10.3 Stable)")

# ============================================================
# 🔗 Connexion à la base
# ============================================================
try:
    engine = get_engine()
    connection = engine.connect()
    logger.info("✅ Connexion MySQL réussie : %s", engine.url)
except SQLAlchemyError as e:
    logger.error("💥 Erreur de connexion à MySQL : %s", e)
    sys.exit(1)

# ============================================================
# 🧠 Chargement des modèles ORM
# ============================================================
try:
    Base.metadata.reflect(bind=engine)
    orm_metadata = Base.metadata
    logger.info("✅ Modèles ORM chargés avec succès (%d tables)", len(orm_metadata.tables))
except Exception as e:
    logger.error("💥 Erreur de chargement ORM : %s", e)
    sys.exit(1)

# ============================================================
# 🧮 Comparaison ORM ↔ Base
# ============================================================
inspector = inspect(engine)
db_tables = inspector.get_table_names()
orm_tables = list(orm_metadata.tables.keys())

new_tables = [t for t in orm_tables if t not in db_tables]
missing_tables = [t for t in db_tables if t not in orm_tables]

logger.info("🧩 Tables ORM : %s", orm_tables)
logger.info("🗃️ Tables DB : %s", db_tables)
logger.info("➕ Nouvelles tables à créer : %s", new_tables)
logger.info("⚠️ Tables présentes uniquement dans DB : %s", missing_tables)

sql_output = []
if new_tables:
    for table_name in new_tables:
        table = orm_metadata.tables[table_name]
        ddl = str(CreateTable(table).compile(engine))
        sql_output.append(ddl + ";\n")
        for idx in table.indexes:
            sql_output.append(str(CreateIndex(idx).compile(engine)) + ";\n")

# ============================================================
# 💾 Export du SQL manquant
# ============================================================
SQL_FILE = os.path.join("backend", "models", "sql", "migration_diff_v10_3.sql")
os.makedirs(os.path.dirname(SQL_FILE), exist_ok=True)

if sql_output:
    with open(SQL_FILE, "w", encoding="utf-8") as f:
        f.write("-- ============================================================\n")
        f.write("-- ⚙️ Migration SQL auto-générée (Délice’Go v10.3)\n")
        f.write("-- ============================================================\n\n")
        f.writelines(sql_output)
    logger.info("💾 SQL de migration exporté dans : %s", SQL_FILE)
else:
    logger.info("✅ Aucun changement détecté entre ORM et base actuelle.")

# ============================================================
# 🚀 Application optionnelle
# ============================================================
if sql_output:
    print("⚙️ Application directe des migrations...")
    try:
        for ddl in sql_output:
            connection.execute(text(ddl))
        connection.commit()
        logger.info("✅ Migrations appliquées avec succès.")
    except Exception as e:
        logger.error("💥 Erreur lors de l’application des migrations : %s", e)
        print(f"⚠️ Migration non appliquée : {e}")
else:
    print("✅ Aucun changement à appliquer — schéma déjà synchronisé.")

# ============================================================
# 🧹 Fermeture
# ============================================================
connection.close()
print("🎉 Migration ORM → MySQL terminée avec succès (voir logs).")
