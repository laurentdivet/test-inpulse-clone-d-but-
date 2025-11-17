#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Tests API Réels - Customer Orders (JWT + MySQL)
------------------------------------------------------------
Objectif :
 - Vérifier que les endpoints internes fonctionnent avec la
   vraie base de données MySQL connectée via SQLAlchemy.
 - Contrôler que la sécurité JWT est opérationnelle.
 - Valider la structure et le contenu minimal des vues SQL :

     • view_customer_orders_summary
     • view_customer_orders_by_store
     • view_customer_orders_by_item
============================================================
"""

import pytest
from fastapi.testclient import TestClient
from main import app
from core.security import create_access_token
from db import get_db

from sqlalchemy import text
from sqlalchemy.exc import OperationalError


client = TestClient(app)


# ============================================================
# 🧩 Fixtures
# ============================================================

@pytest.fixture(scope="module")
def valid_token():
    """Crée un JWT de test valide (bypass login)."""
    return create_access_token("integration_test@delicego.local")


@pytest.fixture(scope="module")
def db_session():
    """
    Fournit une vraie session DB depuis get_db().
    Si la connexion échoue, skip les tests.
    """
    try:
        db_gen = get_db()
        db = next(db_gen)
        yield db
        db.close()
    except OperationalError:
        pytest.skip("🚫 Base de données inaccessible (connexion échouée).")


# ============================================================
# 1️⃣ Sanity check : les vues SQL existent
# ============================================================

def test_views_exist(db_session):
    """Vérifie que les vues SQL nécessaires existent dans la base."""
    result = db_session.execute(
        text("""
            SHOW FULL TABLES
            WHERE Table_type = 'VIEW'
        """)
    ).fetchall()
    view_names = {r[0] for r in result}

    required = {
        "view_customer_orders_summary",
        "view_customer_orders_by_store",
        "view_customer_orders_by_item",
    }
    missing = required - view_names
    assert not missing, f"❌ Vues manquantes : {missing}"


# ============================================================
# 2️⃣ Routes protégées : sans token -> 401
# ============================================================

@pytest.mark.parametrize("endpoint", [
    "/api/internal/customer-orders/summary",
    "/api/internal/customer-orders/by-store",
    "/api/internal/customer-orders/by-item",
])
def test_protected_without_token(endpoint):
    response = client.get(endpoint)
    assert response.status_code == 401
    assert "Not authenticated" in response.text or "Token" in response.text


# ============================================================
# 3️⃣ Tests avec token JWT valide
# ============================================================

@pytest.mark.parametrize("endpoint", [
    "/api/internal/customer-orders/summary",
    "/api/internal/customer-orders/by-store",
    "/api/internal/customer-orders/by-item",
])
def test_protected_with_token(valid_token, endpoint):
    headers = {"Authorization": f"Bearer {valid_token}"}
    response = client.get(endpoint, headers=headers)
    assert response.status_code == 200, f"❌ {endpoint} a échoué"
    assert response.headers["content-type"].startswith("application/json")


# ============================================================
# 4️⃣ Validation du contenu / summary
# ============================================================

def test_summary_content_structure(valid_token):
    """Contrôle la structure minimale de /summary."""
    headers = {"Authorization": f"Bearer {valid_token}"}
    r = client.get("/api/internal/customer-orders/summary", headers=headers)
    assert r.status_code == 200
    data = r.json()
    # Les clés attendues doivent exister même si les valeurs sont nulles
    for key in [
        "total_orders",
        "total_customers",
        "total_revenue",
        "avg_order_value",
        "first_order_date",
        "last_order_date",
    ]:
        assert key in data, f"❌ Clé manquante dans summary : {key}"


# ============================================================
# 5️⃣ Export CSV réel
# ============================================================

def test_export_csv_real(valid_token):
    """Vérifie que le CSV réel est généré correctement."""
    headers = {"Authorization": f"Bearer {valid_token}"}
    r = client.get("/api/internal/customer-orders/export-csv", headers=headers)

    assert r.status_code == 200
    assert "text/csv" in r.headers["content-type"]
    content_disp = r.headers.get("content-disposition", "")
    assert "customer_orders_export" in content_disp or "error.csv" in content_disp
    assert len(r.text) > 0, "❌ CSV vide retourné"
