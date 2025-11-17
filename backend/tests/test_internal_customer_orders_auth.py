#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Tests API - Protection JWT & Endpoints Customer Orders
------------------------------------------------------------
Objectif :
 - Vérifier que les routes internes /api/internal/customer-orders/*
   sont bien protégées par le token JWT.
 - Vérifier qu’un token valide donne bien accès aux endpoints.

Conditions :
 - Les routes d’auth fonctionnent (login/register)
 - Le module backend/core/security.py gère les JWT correctement
============================================================
"""

import pytest
from fastapi.testclient import TestClient
from main import app
from core.security import create_access_token


client = TestClient(app)


# ============================================================
# 1️⃣ Test sans token → 401 attendu
# ============================================================

@pytest.mark.parametrize(
    "endpoint",
    [
        "/api/internal/customer-orders/summary",
        "/api/internal/customer-orders/by-store",
        "/api/internal/customer-orders/by-item",
        "/api/internal/customer-orders/export-csv",
    ],
)
def test_internal_routes_protected(endpoint):
    """
    Vérifie que l'accès sans token JWT est refusé (401).
    """
    response = client.get(endpoint)
    assert response.status_code == 401, f"❌ {endpoint} doit être protégé"
    assert "Not authenticated" in response.text or "Token" in response.text


# ============================================================
# 2️⃣ Test avec token valide → 200 attendu
# ============================================================

@pytest.fixture
def valid_token():
    """
    Génère un token JWT valide via la fonction create_access_token().
    """
    return create_access_token("testuser@example.com")


@pytest.mark.parametrize(
    "endpoint",
    [
        "/api/internal/customer-orders/summary",
        "/api/internal/customer-orders/by-store",
        "/api/internal/customer-orders/by-item",
    ],
)
def test_internal_routes_with_token(valid_token, endpoint):
    """
    Vérifie qu’un token valide permet bien d’accéder aux routes internes.
    """
    headers = {"Authorization": f"Bearer {valid_token}"}
    response = client.get(endpoint, headers=headers)
    assert response.status_code == 200, f"❌ {endpoint} doit être accessible avec token"
    assert response.headers["content-type"].startswith("application/json")
    assert isinstance(response.json(), dict) or isinstance(response.json(), list)


# ============================================================
# 3️⃣ Test CSV export avec token
# ============================================================

def test_export_csv_with_token(valid_token):
    """
    Vérifie que l’export CSV fonctionne avec token JWT.
    """
    headers = {"Authorization": f"Bearer {valid_token}"}
    response = client.get("/api/internal/customer-orders/export-csv", headers=headers)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "customer_orders_export" in response.headers.get("content-disposition", "")

