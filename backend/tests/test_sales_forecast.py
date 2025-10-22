#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test 2️⃣ : Vérification des prévisions de ventes
------------------------------------------------------------
Vérifie que la table sales_forecasts contient des données cohérentes :
 - au moins une prévision
 - chaque prévision est reliée à un produit et un store
"""

from sqlalchemy import text


def test_sales_forecasts_integrity(db_session):
    # Vérifie qu'il y a des prévisions
    total = db_session.execute(text("SELECT COUNT(*) FROM sales_forecasts")).scalar()
    assert total > 0, "Aucune prévision de vente trouvée dans la table sales_forecasts."

    # Vérifie qu'aucune prévision n’a de clé étrangère nulle
    missing = db_session.execute(text("""
        SELECT COUNT(*) FROM sales_forecasts
        WHERE menu_item_id IS NULL OR store_id IS NULL
    """)).scalar()
    assert missing == 0, "Certaines prévisions ont des références nulles à MenuItem ou Store."

    # Vérifie la cohérence entre prévision et menu_item existant
    invalid_items = db_session.execute(text("""
        SELECT COUNT(*) FROM sales_forecasts f
        LEFT JOIN menu_items m ON f.menu_item_id = m.id
        WHERE m.id IS NULL
    """)).scalar()
    assert invalid_items == 0, "Des prévisions font référence à des produits inexistants."
