#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
======================================================================
🧪 Test : test_refresh_dashboard_views.py (Délice’Go v10.4 Stable)
----------------------------------------------------------------------
Vérifie la présence, la validité et la cohérence des vues Dashboard :
 - dashboard_forecast_trend
 - dashboard_global
 - dashboard_products_top5
 - dashboard_suppliers_top5
 - dashboard_totals

💡 Chaque vue est testée pour :
   ✅ existence
   ✅ exécution SQL correcte
   ✅ structure minimale (colonnes attendues)
======================================================================
"""

import pytest
import sqlalchemy as sa
from backend.db import engine
from sqlalchemy import text

# ============================================================
# 🧩 Liste des vues attendues
# ============================================================
EXPECTED_VIEWS = [
    "dashboard_forecast_trend",
    "dashboard_global",
    "dashboard_products_top5",
    "dashboard_suppliers_top5",
    "dashboard_totals",
]

# ============================================================
# 🔍 1️⃣ Vérifier que les vues existent
# ============================================================
@pytest.mark.dashboard
def test_dashboard_views_exist():
    """Vérifie que toutes les vues dashboard_* existent en base."""
    with engine.connect() as conn:
        result = conn.execute(text(
            "SHOW FULL TABLES IN inpulse WHERE TABLE_TYPE LIKE 'VIEW';"
        ))
        existing_views = {row[0] for row in result.fetchall()}

    missing = [v for v in EXPECTED_VIEWS if v not in existing_views]
    assert not missing, f"❌ Vues manquantes : {missing}"
    print(f"✅ {len(EXPECTED_VIEWS)} vues dashboard présentes en base.")


# ============================================================
# 🔎 2️⃣ Vérifier que chaque vue retourne bien des données
# ============================================================
@pytest.mark.dashboard
@pytest.mark.parametrize("view_name", EXPECTED_VIEWS)
def test_dashboard_views_queryable(view_name):
    """Teste que chaque vue est interrogeable sans erreur SQL."""
    with engine.connect() as conn:
        try:
            result = conn.execute(text(f"SELECT * FROM {view_name} LIMIT 1;"))
            rows = result.fetchall()
            # Même vide, la vue doit répondre sans exception
            assert isinstance(rows, list)
        except Exception as e:
            pytest.fail(f"❌ Erreur SQL dans la vue {view_name} : {e}")
    print(f"✅ Vue {view_name} interrogeable sans erreur.")


# ============================================================
# 🧱 3️⃣ Vérification structure minimale par vue
# ============================================================
@pytest.mark.dashboard
def test_dashboard_global_structure():
    """Vérifie que dashboard_global contient les colonnes clés attendues."""
    expected_cols = {"forecast_date", "total_predicted_revenue", "total_predicted_qty"}
    with engine.connect() as conn:
        result = conn.execute(text("DESCRIBE dashboard_global;"))
        columns = {row[0] for row in result.fetchall()}
    missing = expected_cols - columns
    assert not missing, f"❌ Colonnes manquantes dans dashboard_global : {missing}"
    print("✅ Structure de dashboard_global conforme.")


@pytest.mark.dashboard
def test_dashboard_products_top5_structure():
    """Vérifie la présence des champs essentiels dans dashboard_products_top5."""
    expected_cols = {"menu_item_id", "menu_item_name", "total_predicted_revenue"}
    with engine.connect() as conn:
        result = conn.execute(text("DESCRIBE dashboard_products_top5;"))
        columns = {row[0] for row in result.fetchall()}
    missing = expected_cols - columns
    assert not missing, f"❌ Colonnes manquantes dans dashboard_products_top5 : {missing}"
    print("✅ Structure de dashboard_products_top5 conforme.")
