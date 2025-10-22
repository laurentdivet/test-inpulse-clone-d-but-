#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
✅ Test : /api/monitoring/health (sanity check)
------------------------------------------------------------
Vérifie que le backend répond OK et que la base est connectée.
============================================================
"""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

@pytest.mark.db
def test_monitoring_health_endpoint():
    """Test du endpoint /api/monitoring/health."""
    response = client.get("/api/monitoring/health")
    assert response.status_code == 200, f"❌ Statut HTTP inattendu: {response.status_code}"
    data = response.json()
    assert data["status"] == "ok", "❌ Statut général incorrect"
    assert data["database"] == "connected", "❌ Base non connectée"
    assert "pipeline_runs" in data, "❌ Champ pipeline_runs absent"
    print("✅ Endpoint /api/monitoring/health fonctionne correctement.")
