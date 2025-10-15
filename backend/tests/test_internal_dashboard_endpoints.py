#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Test d'intégration – Endpoints Internal Dashboard
------------------------------------------------------------
Vérifie que toutes les routes /api/internal/dashboard/* 
répondent correctement (status HTTP 200 ou données valides).
============================================================
"""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


# ============================================================
# ✅ Liste des endpoints à tester
# ============================================================
ENDPOINTS = [
    "/api/internal/dashboard/overview",
    "/api/internal/dashboard/products/top5",
    "/api/internal/dashboard/suppliers/top5",
    "/api/internal/dashboard/margins",
    "/api/internal/dashboard/trend",
    "/api/internal/dashboard/health",
]


# ============================================================
# 🔎 Tests d'intégration
# ============================================================
@pytest.mark.parametrize("endpoint", ENDPOINTS)
def test_dashboard_internal_endpoints(endpoint):
    """
    Vérifie que chaque endpoint interne du dashboard répond
    sans erreur (200 OK) et retourne un JSON valide.
    """
    response = client.get(endpoint)
    assert response.status_code == 200, f"❌ {endpoint} a échoué ({response.status_code})"
    assert response.headers["content-type"].startswith("application/json")
    assert isinstance(response.json(), dict), "❌ La réponse n’est pas un objet JSON valide."


# ============================================================
# 🩺 Test global de santé (fallback)
# ============================================================
def test_dashboard_health_summary():
    """Vérifie le healthcheck global."""
    r = client.get("/api/internal/dashboard/health")
    assert r.status_code == 200
    data = r.json()
    assert "views_status" in data
    assert isinstance(data["views_status"], dict)
    print(f"✅ Healthcheck complet : {data['views_status']}")
