#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Tests Phase 3 : Notifications, Dashboards & Rapports
------------------------------------------------------------
Tests complets pour :
 - API Notifications (9 endpoints)
 - Dashboard Fournisseurs (5 endpoints)
 - Rapports Business (5 endpoints)
============================================================
"""

import pytest
from datetime import datetime, timedelta
from decimal import Decimal
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.main import app
from backend.db import SessionLocal, engine
from backend.models.notification import Notification, NotificationType, NotificationPriority, NotificationStatus
from backend.models.supplier import Supplier
from backend.models.supplier_order import SupplierOrder
from backend.models.supplier_item import SupplierItem
from backend.models.ingredient import Ingredient
from backend.models.inventory_item import InventoryItem
from backend.models.store import Store
from backend.models.reception_detail import ReceptionDetail

client = TestClient(app)


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture(scope="function")
def db():
    """Fixture DB avec rollback automatique."""
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def sample_store(db):
    """Créer un magasin de test"""
    store = Store(
        name=f"Test Store {datetime.now().timestamp()}",
        address="123 Test St",
        city="Test City",
        postal_code="12345"
    )
    db.add(store)
    db.commit()
    db.refresh(store)
    return store


@pytest.fixture
def sample_supplier(db):
    """Créer un fournisseur de test"""
    supplier = Supplier(
        name="Test Supplier",
        email="test@supplier.com",
        phone="0123456789",
        address="456 Supplier St"
    )
    db.add(supplier)
    db.commit()
    db.refresh(supplier)
    return supplier


@pytest.fixture
def sample_ingredient(db):
    """Créer un ingrédient de test"""
    ingredient = Ingredient(
        name="Test Ingredient",
        category="Test Category",
        unit="kg",
        perishable=True,
        shelf_life_days=7
    )
    db.add(ingredient)
    db.commit()
    db.refresh(ingredient)
    return ingredient


@pytest.fixture
def sample_inventory_item(db, sample_store, sample_ingredient):
    """Créer un item d'inventaire de test"""
    item = InventoryItem(
        store_id=sample_store.id,
        ingredient_id=sample_ingredient.id,
        quantity=10.0,
        reorder_point=50.0,
        reorder_quantity=100.0
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@pytest.fixture
def sample_notification(db, sample_store):
    """Créer une notification de test"""
    notification = Notification(
        type=NotificationType.STOCK_CRITICAL,
        priority=NotificationPriority.HIGH,
        status=NotificationStatus.UNREAD,
        title="Test Notification",
        message="This is a test notification",
        metadata={"store_id": sample_store.id}
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


# ============================================================
# 📬 Tests API Notifications
# ============================================================

def test_list_notifications_empty(client, db):
    """Test GET /api/internal/notifications - Liste vide"""
    response = client.get("/api/internal/notifications")
    assert response.status_code == 200
    data = response.json()
    assert "notifications" in data
    assert "total" in data
    assert isinstance(data["notifications"], list)


def test_list_notifications_with_filters(client, db, sample_notification):
    """Test GET /api/internal/notifications avec filtres"""
    # Filtrer par statut
    response = client.get("/api/internal/notifications?status=UNREAD")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    
    # Filtrer par priorité
    response = client.get("/api/internal/notifications?priority=HIGH")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    
    # Filtrer par type
    response = client.get("/api/internal/notifications?type=STOCK_CRITICAL")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


def test_create_notification(client, db, sample_store):
    """Test POST /api/internal/notifications"""
    notification_data = {
        "type": "STOCK_LOW",
        "priority": "MEDIUM",
        "title": "Stock faible détecté",
        "message": "Le stock est faible pour l'ingrédient X",
        "metadata": {"store_id": sample_store.id, "item_id": 123}
    }
    
    response = client.post("/api/internal/notifications", json=notification_data)
    assert response.status_code == 201
    data = response.json()
    assert data["type"] == "STOCK_LOW"
    assert data["priority"] == "MEDIUM"
    assert data["status"] == "UNREAD"
    assert data["title"] == notification_data["title"]


def test_mark_notification_as_read(client, db, sample_notification):
    """Test PUT /api/internal/notifications/{id}/read"""
    response = client.put(f"/api/internal/notifications/{sample_notification.id}/read")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "READ"
    assert data["read_at"] is not None


def test_archive_notification(client, db, sample_notification):
    """Test PUT /api/internal/notifications/{id}/archive"""
    response = client.put(f"/api/internal/notifications/{sample_notification.id}/archive")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ARCHIVED"
    assert data["archived_at"] is not None


def test_dismiss_notification(client, db, sample_notification):
    """Test PUT /api/internal/notifications/{id}/dismiss"""
    response = client.put(f"/api/internal/notifications/{sample_notification.id}/dismiss")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "DISMISSED"


def test_mark_all_notifications_as_read(client, db, sample_notification):
    """Test PUT /api/internal/notifications/mark-all-read"""
    response = client.put("/api/internal/notifications/mark-all-read")
    assert response.status_code == 200
    data = response.json()
    assert data["marked_count"] >= 1


def test_notification_stats(client, db, sample_notification):
    """Test GET /api/internal/notifications/stats"""
    response = client.get("/api/internal/notifications/stats?days=7")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "by_type" in data
    assert "by_priority" in data
    assert "by_status" in data
    assert data["total"] >= 1


def test_generate_stock_alerts(client, db, sample_inventory_item):
    """Test POST /api/internal/notifications/alerts/generate-stock"""
    response = client.post("/api/internal/notifications/alerts/generate-stock")
    assert response.status_code == 200
    data = response.json()
    assert "generated_count" in data
    assert isinstance(data["generated_count"], int)


def test_generate_purchase_alerts(client, db):
    """Test POST /api/internal/notifications/alerts/generate-purchases"""
    response = client.post("/api/internal/notifications/alerts/generate-purchases")
    assert response.status_code == 200
    data = response.json()
    assert "generated_count" in data
    assert isinstance(data["generated_count"], int)


def test_notification_not_found(client):
    """Test erreur 404 pour notification inexistante"""
    response = client.put("/api/internal/notifications/99999/read")
    assert response.status_code == 404


# ============================================================
# 🏆 Tests Dashboard Fournisseurs
# ============================================================

@pytest.fixture
def sample_supplier_with_orders(db, sample_supplier, sample_store, sample_ingredient):
    """Créer fournisseur avec commandes pour tests performance"""
    # Créer supplier_item
    supplier_item = SupplierItem(
        supplier_id=sample_supplier.id,
        ingredient_id=sample_ingredient.id,
        unit_price=10.0,
        min_order_quantity=5.0,
        delivery_days=2
    )
    db.add(supplier_item)
    db.commit()
    
    # Créer plusieurs commandes
    for i in range(3):
        order = SupplierOrder(
            store_id=sample_store.id,
            supplier_id=sample_supplier.id,
            status="received",
            order_date=datetime.now() - timedelta(days=30 * i),
            expected_delivery=datetime.now() - timedelta(days=30 * i - 2),
            sent_at=datetime.now() - timedelta(days=30 * i),
            received_at=datetime.now() - timedelta(days=30 * i - 2)
        )
        db.add(order)
        db.commit()
        
        # Ajouter détails réception avec conformité variable
        reception = ReceptionDetail(
            supplier_order_id=order.id,
            supplier_item_id=supplier_item.id,
            ordered_quantity=100.0,
            received_quantity=100.0 if i == 0 else 95.0,  # 1ère commande parfaite
            notes="Test reception"
        )
        db.add(reception)
    
    db.commit()
    db.refresh(sample_supplier)
    return sample_supplier


def test_supplier_performance(client, db, sample_supplier_with_orders):
    """Test GET /api/internal/suppliers/{id}/performance"""
    response = client.get(f"/api/internal/suppliers/{sample_supplier_with_orders.id}/performance?days=90")
    assert response.status_code == 200
    data = response.json()
    
    assert "supplier_id" in data
    assert "supplier_name" in data
    assert "period_days" in data
    assert "global_score" in data
    assert "rating" in data
    assert "conformity" in data
    assert "delivery" in data
    assert "price" in data
    
    # Vérifier score entre 0 et 100
    assert 0 <= data["global_score"] <= 100
    assert data["rating"] in ["Excellent", "Bon", "Moyen", "Faible"]


def test_supplier_ranking(client, db, sample_supplier_with_orders):
    """Test GET /api/internal/suppliers/ranking"""
    response = client.get("/api/internal/suppliers/ranking?metric=score&days=90")
    assert response.status_code == 200
    data = response.json()
    
    assert "ranking" in data
    assert "metric" in data
    assert "period_days" in data
    assert isinstance(data["ranking"], list)
    
    if len(data["ranking"]) > 0:
        supplier = data["ranking"][0]
        assert "supplier_id" in supplier
        assert "supplier_name" in supplier
        assert "score" in supplier
        assert "rank" in supplier


def test_supplier_performance_history(client, db, sample_supplier_with_orders):
    """Test GET /api/internal/suppliers/{id}/performance-history"""
    response = client.get(f"/api/internal/suppliers/{sample_supplier_with_orders.id}/performance-history?months=12")
    assert response.status_code == 200
    data = response.json()
    
    assert "supplier_id" in data
    assert "supplier_name" in data
    assert "months" in data
    assert "history" in data
    assert isinstance(data["history"], list)


def test_supplier_price_analysis(client, db, sample_supplier_with_orders):
    """Test GET /api/internal/suppliers/{id}/price-analysis"""
    response = client.get(f"/api/internal/suppliers/{sample_supplier_with_orders.id}/price-analysis?days=90")
    assert response.status_code == 200
    data = response.json()
    
    assert "supplier_id" in data
    assert "supplier_name" in data
    assert "period_days" in data
    assert "items_analysis" in data
    assert isinstance(data["items_analysis"], list)


def test_compare_suppliers(client, db, sample_supplier_with_orders):
    """Test GET /api/internal/suppliers/compare"""
    supplier_ids = f"{sample_supplier_with_orders.id}"
    response = client.get(f"/api/internal/suppliers/compare?supplier_ids={supplier_ids}&days=90")
    assert response.status_code == 200
    data = response.json()
    
    assert "comparison" in data
    assert "period_days" in data
    assert isinstance(data["comparison"], list)


def test_supplier_not_found(client):
    """Test erreur 404 pour fournisseur inexistant"""
    response = client.get("/api/internal/suppliers/99999/performance")
    assert response.status_code == 404


# ============================================================
# 📊 Tests Rapports Business
# ============================================================

@pytest.fixture
def sample_orders_for_reports(db, sample_supplier, sample_store, sample_ingredient):
    """Créer des commandes pour tester les rapports"""
    supplier_item = SupplierItem(
        supplier_id=sample_supplier.id,
        ingredient_id=sample_ingredient.id,
        unit_price=10.0,
        min_order_quantity=5.0,
        delivery_days=2
    )
    db.add(supplier_item)
    db.commit()
    
    # Créer commandes sur plusieurs jours avec prix variables
    for i in range(5):
        order = SupplierOrder(
            store_id=sample_store.id,
            supplier_id=sample_supplier.id,
            status="received",
            order_date=datetime.now() - timedelta(days=i * 7),
            expected_delivery=datetime.now() - timedelta(days=i * 7 - 2),
            sent_at=datetime.now() - timedelta(days=i * 7),
            received_at=datetime.now() - timedelta(days=i * 7 - 2)
        )
        db.add(order)
        db.commit()
        
        reception = ReceptionDetail(
            supplier_order_id=order.id,
            supplier_item_id=supplier_item.id,
            ordered_quantity=100.0,
            received_quantity=100.0,
            notes=f"Order {i}"
        )
        db.add(reception)
    
    db.commit()
    return supplier_item


def test_purchase_costs_report(client, db, sample_orders_for_reports):
    """Test GET /api/internal/reports/purchase-costs"""
    start_date = (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")
    
    response = client.get(
        f"/api/internal/reports/purchase-costs"
        f"?start_date={start_date}&end_date={end_date}&group_by=week"
    )
    assert response.status_code == 200
    data = response.json()
    
    assert "start_date" in data
    assert "end_date" in data
    assert "group_by" in data
    assert "total_cost" in data
    assert "periods" in data
    assert isinstance(data["periods"], list)


def test_price_evolution_report(client, db, sample_orders_for_reports):
    """Test GET /api/internal/reports/price-evolution"""
    start_date = (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")
    
    response = client.get(
        f"/api/internal/reports/price-evolution"
        f"?ingredient_id={sample_orders_for_reports.ingredient_id}"
        f"&start_date={start_date}&end_date={end_date}"
    )
    assert response.status_code == 200
    data = response.json()
    
    assert "ingredient_id" in data
    assert "ingredient_name" in data
    assert "start_date" in data
    assert "end_date" in data
    assert "evolution" in data
    assert isinstance(data["evolution"], list)


def test_forecast_roi_report(client, db):
    """Test GET /api/internal/reports/forecast-roi"""
    response = client.get("/api/internal/reports/forecast-roi?days=30")
    assert response.status_code == 200
    data = response.json()
    
    assert "period_days" in data
    assert "total_forecasts" in data
    assert "with_actuals" in data
    assert "accuracy_rate" in data
    assert "cost_savings" in data
    assert "roi_percent" in data


def test_top_purchases_report(client, db, sample_orders_for_reports):
    """Test GET /api/internal/reports/top-purchases"""
    start_date = (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")
    
    response = client.get(
        f"/api/internal/reports/top-purchases"
        f"?start_date={start_date}&end_date={end_date}&metric=cost&limit=10"
    )
    assert response.status_code == 200
    data = response.json()
    
    assert "start_date" in data
    assert "end_date" in data
    assert "metric" in data
    assert "limit" in data
    assert "top_items" in data
    assert isinstance(data["top_items"], list)


def test_order_optimization_report(client, db, sample_orders_for_reports):
    """Test GET /api/internal/reports/order-optimization"""
    response = client.get("/api/internal/reports/order-optimization?days=30")
    assert response.status_code == 200
    data = response.json()
    
    assert "period_days" in data
    assert "recommendations" in data
    assert isinstance(data["recommendations"], list)


def test_reports_invalid_dates(client):
    """Test erreur avec dates invalides"""
    response = client.get(
        "/api/internal/reports/purchase-costs"
        "?start_date=invalid&end_date=2025-01-01"
    )
    assert response.status_code == 422  # Validation error


# ============================================================
# 🎯 Tests Intégration
# ============================================================

def test_full_workflow_notification_to_report(client, db, sample_store, sample_supplier, sample_ingredient):
    """Test workflow complet : Alerte stock → Notification → Analyse fournisseur → Rapport"""
    
    # 1. Créer item avec stock critique
    inventory_item = InventoryItem(
        store_id=sample_store.id,
        ingredient_id=sample_ingredient.id,
        quantity=5.0,  # Stock très faible
        reorder_point=50.0,
        reorder_quantity=100.0
    )
    db.add(inventory_item)
    db.commit()
    
    # 2. Générer alertes stocks
    response = client.post("/api/internal/notifications/alerts/generate-stock")
    assert response.status_code == 200
    
    # 3. Vérifier notification créée
    response = client.get("/api/internal/notifications?status=UNREAD&type=STOCK_CRITICAL")
    assert response.status_code == 200
    notifications = response.json()["notifications"]
    assert len(notifications) > 0
    
    # 4. Analyser performance fournisseur
    response = client.get(f"/api/internal/suppliers/{sample_supplier.id}/performance")
    assert response.status_code == 200
    performance = response.json()
    assert "global_score" in performance
    
    # 5. Générer rapport coûts
    start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")
    response = client.get(
        f"/api/internal/reports/purchase-costs"
        f"?start_date={start_date}&end_date={end_date}"
    )
    assert response.status_code == 200
    assert "total_cost" in response.json()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
