#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Tests API - Protection JWT & Mock SQL (v13.3)
------------------------------------------------------------
Vérifie :
 - Que les routes internes sont bien protégées par JWT
 - Que les endpoints renvoient les bons champs même sans vraie DB

Simulation :
 - Mock du comportement SQLAlchemy (Session.execute)
 - Données fictives pour tester les réponses JSON
============================================================
"""

import pytest
from fastapi.testclient import TestClient
from main import app
from core.security import create_access_token

from sqlalchemy.orm import Session


client = TestClient(app)


# ============================================================
# 🔧 Mock DB - Simulation des vues SQL
# ============================================================

class FakeResult:
    """Mock pour simuler .mappings().first() et .mappings().all()."""

    def __init__(self, rows):
        self._rows = rows

    def mappings(self):
        return self

    def first(self):
        return self._rows[0] if self._rows else None

    def all(self):
        return self._rows


class FakeSession(Session):
    """Simule une session SQLAlchemy pour nos tests."""

    def execute(self, sql):
        sql_str = str(sql).lower()

        if "view_customer_orders_summary" in sql_str:
            return FakeResult([
                {
                    "total_orders": 5,
                    "total_customers": 3,
                    "total_revenue": 250.0,
                    "avg_order_value": 50.0,
                    "first_order_date": None,
                    "last_order_date": None,
                }
            ])
        elif "view_customer_orders_by_store" in sql_str:
            return FakeResult([
                {
                    "store_name": "Carrefour Bergerac",
                    "order_count": 5,
                    "total_spent": 250.0,
                }
            ])
        elif "view_customer_orders_by_item" in sql_str:
            return FakeResult([
                {
                    "item_name": "Poulet Thaï",
                    "total_quantity": 20,
                    "total_spent": 250.0,
                }
            ])
        else:
            return FakeResult([])


# ============================================================
# 🧩 Fixtures
# ============================================================

@pytest.fixture
def valid_token():
    """Crée un JWT de test valide."""
    return create_access_token("mockuser@example.com")


@pytest.fixture
def mock_db():
    """Remplace la dépendance get_db par une fausse session SQL."""
    from backend.db import get_db
    from main import app
    
    def _fake_get_db():
        yield FakeSession()
    
    app.dependency_overrides[get_db] = _fake_get_db
    yield
    # Cleanup
    app.dependency_overrides.clear()


# ============================================================
# 1️⃣ Protection JWT
# ============================================================

@pytest.mark.parametrize("endpoint", [
    "/api/internal/customer-orders/summary",
    "/api/internal/customer-orders/by-store",
    "/api/internal/customer-orders/by-item",
])
def test_protected_routes_without_token(endpoint):
    """Accès interdit sans token."""
    response = client.get(endpoint)
    assert response.status_code == 401
    assert "Not authenticated" in response.text or "Token" in response.text


# ============================================================
# 2️⃣ Tests avec token valide + mock DB
# ============================================================

def test_summary_with_token_and_mock(valid_token, mock_db):
    """Vérifie que /summary renvoie les bons champs et valeurs."""
    headers = {"Authorization": f"Bearer {valid_token}"}
    r = client.get("/api/internal/customer-orders/summary", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data["total_orders"] == 5
    assert data["avg_order_value"] == 50.0


def test_by_store_with_token_and_mock(valid_token, mock_db):
    """Vérifie /by-store."""
    headers = {"Authorization": f"Bearer {valid_token}"}
    r = client.get("/api/internal/customer-orders/by-store", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert data[0]["store_name"] == "Carrefour Bergerac"


def test_by_item_with_token_and_mock(valid_token, mock_db):
    """Vérifie /by-item."""
    headers = {"Authorization": f"Bearer {valid_token}"}
    r = client.get("/api/internal/customer-orders/by-item", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert data[0]["item_name"] == "Poulet Thaï"


def test_export_csv_with_token_and_mock(valid_token, mock_db):
    """Vérifie que le CSV est généré même sans DB réelle."""
    headers = {"Authorization": f"Bearer {valid_token}"}
    r = client.get("/api/internal/customer-orders/export-csv", headers=headers)
    assert r.status_code == 200
    assert "text/csv" in r.headers["content-type"]
    assert "customer_orders_export" in r.headers["content-disposition"]
