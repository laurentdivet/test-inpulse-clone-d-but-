#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Migration Python : Harmonisation de la table sales (v3)
------------------------------------------------------------
Objectif :
 - Vérifie et ajoute la colonne total_cost si absente
 - S'assure que sales_date est bien DATETIME
 - Crée les index ORM si manquants
Compatible : backend-stable-v1 (Phase 9.16)
============================================================
"""

import logging
import sqlalchemy as sa
from sqlalchemy import text, inspect
from backend.db import engine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)


def column_exists(conn, table_name: str, column_name: str) -> bool:
    query = text("""
        SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = :table
          AND COLUMN_NAME = :column;
    """)
    result = conn.execute(query, {"table": table_name, "column": column_name}).scalar()
    return result > 0


def index_exists(conn, table_name: str, index_name: str) -> bool:
    query = text("""
        SELECT COUNT(*) FROM INFORMATION_SCHEMA.STATISTICS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = :table
          AND INDEX_NAME = :index;
    """)
    result = conn.execute(query, {"table": table_name, "index": index_name}).scalar()
    return result > 0


def migrate_sales_harmonize():
    """Migration idempotente alignant ORM ↔ DB pour la table sales."""
    with engine.begin() as conn:
        logging.info("🔎 Vérification de la table 'sales'...")

        # 1️⃣ Ajout colonne total_cost
        if not column_exists(conn, "sales", "total_cost"):
            logging.info("➕ Ajout de la colonne 'total_cost'...")
            conn.execute(text("""
                ALTER TABLE sales
                ADD COLUMN total_cost FLOAT DEFAULT 0.0
                COMMENT 'Coût total de revient de la vente (€ HT estimé)'
                AFTER total_price;
            """))
            logging.info("✅ Colonne 'total_cost' ajoutée.")
        else:
            logging.info("ℹ️ Colonne 'total_cost' déjà présente.")

        # 2️⃣ Vérification du type de sales_date
        result = conn.execute(text("""
            SELECT DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'sales'
              AND COLUMN_NAME = 'sales_date';
        """)).scalar()

        if result != "datetime":
            logging.info("🔧 Correction du type de 'sales_date' (DATETIME)...")
            conn.execute(text("""
                ALTER TABLE sales
                MODIFY COLUMN sales_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                COMMENT 'Date et heure de la vente (corrigé ORM)';
            """))
            logging.info("✅ Type 'sales_date' corrigé.")
        else:
            logging.info("ℹ️ Colonne 'sales_date' déjà au bon format.")

        # 3️⃣ Création des index manquants
        for index_name, col in [
            ("ix_sales_store_id", "store_id"),
            ("ix_sales_menu_item_id", "menu_item_id"),
            ("ix_sales_order_id", "order_id"),
            ("ix_sales_sales_date", "sales_date"),
        ]:
            if not index_exists(conn, "sales", index_name):
                logging.info(f"➕ Création de l’index {index_name}...")
                conn.execute(text(f"CREATE INDEX {index_name} ON sales({col});"))
            else:
                logging.info(f"ℹ️ Index {index_name} déjà présent.")

        logging.info("✅ Harmonisation de 'sales' terminée avec succès.")


if __name__ == "__main__":
    migrate_sales_harmonize()
