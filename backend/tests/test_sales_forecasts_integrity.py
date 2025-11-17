#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test de l'intégrité des foreign keys dans forecast_details.
"""

from sqlalchemy import text
from backend.db import SessionLocal


def test_forecast_details_foreign_keys():
    """
    Vérifie qu'aucun forecast_detail n'a de foreign keys NULL.
    Tous les store_id et menu_item_id doivent référencer des enregistrements existants.
    """
    db = SessionLocal()
    try:
        # Compter les forecast_details avec store_id NULL ou menu_item_id NULL
        count_nulls = db.execute(text("""
            SELECT COUNT(*) 
            FROM forecast_details 
            WHERE store_id IS NULL OR menu_item_id IS NULL
        """)).scalar()

        assert count_nulls == 0, (
            f"❌ {count_nulls} forecast_details ont des foreign keys NULL "
            f"(store_id ou menu_item_id)"
        )

        # Vérifier que tous les store_id existent
        count_invalid_stores = db.execute(text("""
            SELECT COUNT(*)
            FROM forecast_details fd
            LEFT JOIN stores s ON fd.store_id = s.id
            WHERE s.id IS NULL
        """)).scalar()

        assert count_invalid_stores == 0, (
            f"❌ {count_invalid_stores} forecast_details référencent des store_id inexistants"
        )

        # Vérifier que tous les menu_item_id existent
        count_invalid_items = db.execute(text("""
            SELECT COUNT(*)
            FROM forecast_details fd
            LEFT JOIN menu_items mi ON fd.menu_item_id = mi.id
            WHERE mi.id IS NULL
        """)).scalar()

        assert count_invalid_items == 0, (
            f"❌ {count_invalid_items} forecast_details référencent des menu_item_id inexistants"
        )

        print("✅ Tous les forecast_details ont des foreign keys valides")

    finally:
        db.close()
