#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧩 Migration SQLAlchemy : Ajout de cost_price à menu_items
------------------------------------------------------------
Version : backend-stable-v1 (Phase 9.16)
Objectif :
 - Vérifie si la colonne 'cost_price' existe déjà
 - Si absente → ajoute la colonne dans la table menu_items
 - Compatible MySQL / SQLAlchemy Core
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

def migrate_cost_price():
    """Ajoute la colonne cost_price à menu_items si elle n’existe pas."""
    with engine.connect() as conn:
        inspector = inspect(conn)
        columns = [col["name"] for col in inspector.get_columns("menu_items")]

        if "cost_price" in columns:
            logging.info("ℹ️ La colonne 'cost_price' existe déjà — aucune action nécessaire.")
            return

        logging.info("🧩 Ajout de la colonne 'cost_price' à menu_items...")

        try:
            conn.execute(
                text("""
                    ALTER TABLE menu_items
                    ADD COLUMN cost_price FLOAT DEFAULT 0.0
                    COMMENT 'Coût de revient (recette ou coût moyen €)'
                    AFTER selling_price;
                """)
            )
            conn.commit()
            logging.info("✅ Colonne 'cost_price' ajoutée avec succès à menu_items.")
        except Exception as e:
            logging.error(f"❌ Erreur lors de la migration : {e}")
            conn.rollback()

if __name__ == "__main__":
    migrate_cost_price()
