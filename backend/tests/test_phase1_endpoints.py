#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
✅ Tests Phase 1 - Nouveaux Endpoints
------------------------------------------------------------
Tests des 3 nouveaux routers :
 1. Dashboard Multi-magasins
 2. Gestion Stocks Avancée
 3. Qualité des Prévisions
============================================================
"""

import pytest
from fastapi.testclient import TestClient
from decimal import Decimal

from backend.main import app
from backend.db import SessionLocal
from backend.models.store import Store
from backend.models.inventory_item import InventoryItem
from backend.models.stock_movement import StockMovement
from backend.models.pipeline_run import PipelineRun


@pytest.fixture
def client():
    """Client de test FastAPI"""
    return TestClient(app)


@pytest.fixture
def db():
    """Session de base de données"""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


# ============================================================
# 🏪 Tests Dashboard Multi-Magasins
# ============================================================

def test_stores_overview(client, db):
    """Test GET /api/internal/stores/overview"""
    
    response = client.get("/api/internal/stores/overview")
    assert response.status_code == 200
    
    data = response.json()
    assert "total_stores" in data
    assert "active_stores" in data
    assert "global_revenue_yesterday" in data
    assert "global_forecast_today" in data
    assert "stores" in data
    assert isinstance(data["stores"], list)


def test_store_kpis(client, db):
    """Test GET /api/internal/stores/{store_id}/kpis"""
    
    # Récupérer un magasin existant
    store = db.query(Store).filter(Store.is_active == True).first()
    
    if not store:
        pytest.skip("Aucun magasin actif trouvé")
    
    response = client.get(f"/api/internal/stores/{store.id}/kpis?days=7")
    assert response.status_code == 200
    
    data = response.json()
    assert "store" in data
    assert data["store"]["id"] == store.id
    assert "revenue" in data
    assert "top_products" in data
    assert "inventory" in data


def test_stores_comparison(client, db):
    """Test GET /api/internal/stores/comparison"""
    
    response = client.get("/api/internal/stores/comparison?days=7&metric=revenue")
    assert response.status_code == 200
    
    data = response.json()
    assert "ranking" in data
    assert "averages" in data
    assert "stores_count" in data
    
    # Vérifier que le ranking est trié
    if len(data["ranking"]) > 1:
        assert data["ranking"][0]["rank"] == 1


def test_store_history(client, db):
    """Test GET /api/internal/stores/{store_id}/history"""
    
    store = db.query(Store).first()
    
    if not store:
        pytest.skip("Aucun magasin trouvé")
    
    response = client.get(f"/api/internal/stores/{store.id}/history?days=7")
    assert response.status_code == 200
    
    data = response.json()
    assert "history" in data
    assert isinstance(data["history"], list)


def test_list_stores(client, db):
    """Test GET /api/internal/stores"""
    
    response = client.get("/api/internal/stores")
    assert response.status_code == 200
    
    data = response.json()
    assert "count" in data
    assert "stores" in data


# ============================================================
# 📦 Tests Gestion Stocks
# ============================================================

def test_create_stock_movement(client, db):
    """Test POST /api/internal/inventory/movement"""
    
    # Créer un article test si nécessaire
    item = db.query(InventoryItem).first()
    
    if not item:
        item = InventoryItem(
            name="Test Item Phase 1",
            unit="kg",
            unit_price=Decimal("10.50"),
            quantity=Decimal("100.0"),
            category="test"
        )
        db.add(item)
        db.commit()
        db.refresh(item)
    
    movement_data = {
        "inventory_item_id": item.id,
        "movement_type": "ENTRY",
        "quantity": 50.0,
        "notes": "Test mouvement Phase 1"
    }
    
    response = client.post("/api/internal/inventory/movement", json=movement_data)
    assert response.status_code == 200
    
    data = response.json()
    assert "movement_id" in data
    assert "new_quantity" in data
    assert data["new_quantity"] > 0


def test_get_item_movement_history(client, db):
    """Test GET /api/internal/inventory/{item_id}/history"""
    
    item = db.query(InventoryItem).first()
    
    if not item:
        pytest.skip("Aucun article trouvé")
    
    response = client.get(f"/api/internal/inventory/{item.id}/history?limit=10")
    assert response.status_code == 200
    
    data = response.json()
    assert "item" in data
    assert "movements" in data
    assert isinstance(data["movements"], list)


def test_get_stock_alerts(client, db):
    """Test GET /api/internal/inventory/alerts"""
    
    response = client.get("/api/internal/inventory/alerts")
    assert response.status_code == 200
    
    data = response.json()
    assert "alerts_count" in data
    assert "critical_count" in data
    assert "warning_count" in data
    assert "alerts" in data


def test_update_alert_threshold(client, db):
    """Test PUT /api/internal/inventory/{item_id}/alert-threshold"""
    
    item = db.query(InventoryItem).first()
    
    if not item:
        pytest.skip("Aucun article trouvé")
    
    update_data = {
        "reorder_threshold": 25.0
    }
    
    response = client.put(
        f"/api/internal/inventory/{item.id}/alert-threshold",
        json=update_data
    )
    assert response.status_code == 200
    
    data = response.json()
    assert "new_threshold" in data
    assert data["new_threshold"] == 25.0


def test_get_stock_valorization(client, db):
    """Test GET /api/internal/inventory/valorization"""
    
    response = client.get("/api/internal/inventory/valorization")
    assert response.status_code == 200
    
    data = response.json()
    assert "total_value" in data
    assert "items_count" in data
    assert "by_category" in data
    assert "by_store" in data


def test_create_inventory_count(client, db):
    """Test POST /api/internal/inventory/count"""
    
    item = db.query(InventoryItem).first()
    
    if not item:
        pytest.skip("Aucun article trouvé")
    
    count_data = {
        "inventory_item_id": item.id,
        "counted_quantity": float(item.quantity) + 10.0,
        "notes": "Test inventaire Phase 1"
    }
    
    response = client.post("/api/internal/inventory/count", json=count_data)
    assert response.status_code == 200
    
    data = response.json()
    assert "variance" in data
    assert "adjustment_created" in data


def test_get_consumption_analysis(client, db):
    """Test GET /api/internal/inventory/consumption-analysis"""
    
    response = client.get("/api/internal/inventory/consumption-analysis?days=7")
    assert response.status_code == 200
    
    data = response.json()
    assert "period" in data
    assert "analysis" in data


def test_export_stock(client, db):
    """Test GET /api/internal/inventory/export"""
    
    response = client.get("/api/internal/inventory/export?format=json")
    assert response.status_code == 200
    
    data = response.json()
    assert "items_count" in data
    assert "total_value" in data
    assert "items" in data


# ============================================================
# 📊 Tests Qualité des Prévisions
# ============================================================

def test_get_latest_metrics(client, db):
    """Test GET /api/internal/monitoring/model-quality/latest"""
    
    response = client.get("/api/internal/monitoring/model-quality/latest")
    assert response.status_code == 200
    
    data = response.json()
    assert "metrics" in data or "message" in data


def test_get_metrics_history(client, db):
    """Test GET /api/internal/monitoring/model-quality/history"""
    
    response = client.get(
        "/api/internal/monitoring/model-quality/history?days=30"
    )
    assert response.status_code == 200
    
    data = response.json()
    assert "period" in data
    assert "runs_count" in data
    assert "averages" in data
    assert "history" in data


def test_compare_periods(client, db):
    """Test GET /api/internal/monitoring/model-quality/compare"""
    
    response = client.get(
        "/api/internal/monitoring/model-quality/compare"
        "?period1_days=7&period2_days=30"
    )
    assert response.status_code == 200
    
    data = response.json()
    assert "period1" in data
    assert "period2" in data
    assert "evolution" in data


def test_detect_model_drift(client, db):
    """Test GET /api/internal/monitoring/model-quality/drift-detection"""
    
    response = client.get(
        "/api/internal/monitoring/model-quality/drift-detection"
        "?threshold_pct=10.0"
    )
    assert response.status_code == 200
    
    data = response.json()
    assert "drift_detected" in data
    assert "drift_pct" in data
    assert "recommendation" in data


# ============================================================
# 🏃 Exécution des tests
# ============================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
