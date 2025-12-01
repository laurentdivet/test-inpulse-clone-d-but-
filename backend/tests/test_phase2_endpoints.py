#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Tests Phase 2 : Workflow Achats & Commandes Auto
------------------------------------------------------------
Tests complets pour :
 - API Workflow Achats (9 endpoints)
 - Suggestions achats automatiques
 - Réception avec écarts
 - Mise à jour stocks
============================================================
"""

import pytest
from datetime import datetime, timedelta
from decimal import Decimal
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.main import app
from backend.db import SessionLocal, engine, Base
from backend.models.supplier_order import SupplierOrder
from backend.models.reception_detail import ReceptionDetail
from backend.models.supplier import Supplier
from backend.models.supplier_item import SupplierItem
from backend.models.ingredient import Ingredient
from backend.models.inventory_item import InventoryItem
from backend.models.store import Store
from backend.models.user import User
from backend.models.menu_item import MenuItem
from backend.models.recipe import Recipe
from backend.models.recipe_ingredient import RecipeIngredient
from backend.models.forecast_detail import ForecastDetail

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


@pytest.fixture(scope="function")
def test_data(db: Session):
    """Données de test complètes."""
    
    # Store - NE PAS SPÉCIFIER L'ID pour éviter les duplicates
    store = Store(
        name=f"Store Test {datetime.now().timestamp()}",
        address="123 Test St",
        created_at=datetime.now()
    )
    db.add(store)
    
    # User
    user = User(
        id=1,
        email="test@example.com",
        password_hash="hashed",
        created_at=datetime.now()
    )
    db.add(user)
    
    # Supplier
    supplier = Supplier(
        id=1,
        name="Fournisseur Test",
        contact_name="Contact Test",
        email="contact@test.com",
        created_at=datetime.now()
    )
    db.add(supplier)
    
    # Ingredients
    ingredient1 = Ingredient(
        id=1,
        name="Tomate",
        unit="kg",
        created_at=datetime.now()
    )
    ingredient2 = Ingredient(
        id=2,
        name="Mozzarella",
        unit="kg",
        created_at=datetime.now()
    )
    db.add_all([ingredient1, ingredient2])
    
    # SupplierItems
    si1 = SupplierItem(
        id=1,
        supplier_id=1,
        inventory_item_id=1,
        unit_price=Decimal("2.50"),
        min_order_qty=Decimal("10"),
        created_at=datetime.now()
    )
    si2 = SupplierItem(
        id=2,
        supplier_id=1,
        inventory_item_id=2,
        unit_price=Decimal("8.00"),
        min_order_qty=Decimal("5"),
        created_at=datetime.now()
    )
    db.add_all([si1, si2])
    
    # InventoryItems
    inv1 = InventoryItem(
        id=1,
        store_id=1,
        reference_type="ingredient",
        reference_name="Tomate",
        quantity=Decimal("5.0"),  # Stock bas
        updated_at=datetime.now()
    )
    inv2 = InventoryItem(
        id=2,
        store_id=1,
        reference_type="ingredient",
        reference_name="Mozzarella",
        quantity=Decimal("3.0"),  # Stock bas
        updated_at=datetime.now()
    )
    db.add_all([inv1, inv2])
    
    # MenuItem
    menu_item = MenuItem(
        id=1,
        name="Pizza Margherita",
        selling_price=Decimal("12.00"),  # 'selling_price' pas 'price'
        cost_price=Decimal("5.00"),
        category="plats",
        created_at=datetime.now()
    )
    db.add(menu_item)
    
    # Recipe
    recipe = Recipe(
        id=1,
        menu_item_id=1,
        name="Recette Pizza",
        created_at=datetime.now()
    )
    db.add(recipe)
    
    # RecipeIngredients
    ri1 = RecipeIngredient(
        id=1,
        recipe_id=1,
        ingredient_id=1,
        quantity=Decimal("0.2"),  # 200g tomate par pizza
        created_at=datetime.now()
    )
    ri2 = RecipeIngredient(
        id=2,
        recipe_id=1,
        ingredient_id=2,
        quantity=Decimal("0.15"),  # 150g mozzarella par pizza
        created_at=datetime.now()
    )
    db.add_all([ri1, ri2])
    
    # Forecasts J+1 à J+7
    for i in range(1, 8):
        forecast = ForecastDetail(
            store_id=1,
            menu_item_id=1,
            date=datetime.now() + timedelta(days=i),
            predicted_quantity=Decimal("20.0"),  # 20 pizzas/jour
            created_at=datetime.now()
        )
        db.add(forecast)
    
    db.commit()
    
    return {
        "store": store,
        "user": user,
        "supplier": supplier,
        "ingredients": [ingredient1, ingredient2],
        "supplier_items": [si1, si2],
        "inventory_items": [inv1, inv2]
    }


# ============================================================
# Tests Workflow Achats
# ============================================================

def test_create_purchase_order(test_data):
    """Test création commande DRAFT."""
    
    response = client.post(
        "/api/internal/purchases/orders",
        json={
            "store_id": 1,
            "supplier_id": 1,
            "lines": [
                {"supplier_item_id": 1, "quantity": 20.0},
                {"supplier_item_id": 2, "quantity": 10.0}
            ]
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["order"]["status"] == "DRAFT"
    assert data["order"]["store_id"] == 1
    assert data["order"]["supplier_id"] == 1
    assert len(data["lines"]) == 2
    assert data["order"]["total_amount"] > 0


def test_send_purchase_order(test_data, db: Session):
    """Test envoi commande DRAFT → SENT."""
    
    # Créer order DRAFT
    order = SupplierOrder(
        store_id=1,
        supplier_id=1,
        status="DRAFT",
        total_amount=Decimal("100.00"),
        created_at=datetime.now()
    )
    db.add(order)
    db.commit()
    
    # Envoyer
    response = client.put(f"/api/internal/purchases/orders/{order.id}/send")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["order"]["status"] == "SENT"
    assert data["order"]["sent_at"] is not None


def test_confirm_purchase_order(test_data, db: Session):
    """Test confirmation SENT → CONFIRMED."""
    
    order = SupplierOrder(
        store_id=1,
        supplier_id=1,
        status="SENT",
        total_amount=Decimal("100.00"),
        sent_at=datetime.now(),
        created_at=datetime.now()
    )
    db.add(order)
    db.commit()
    
    response = client.put(f"/api/internal/purchases/orders/{order.id}/confirm")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["order"]["status"] == "CONFIRMED"
    assert data["order"]["confirmed_at"] is not None


def test_receive_purchase_order_with_variances(test_data, db: Session):
    """Test réception avec écarts quantité/prix."""
    
    # Order CONFIRMED
    order = SupplierOrder(
        store_id=1,
        supplier_id=1,
        status="CONFIRMED",
        total_amount=Decimal("100.00"),
        confirmed_at=datetime.now(),
        created_at=datetime.now()
    )
    db.add(order)
    db.commit()
    
    # Ajouter ligne d'achat
    from backend.models.purchase import Purchase
    purchase = Purchase(
        supplier_order_id=order.id,
        inventory_item_id=1,
        quantity=Decimal("20.0"),
        unit_cost=Decimal("2.50"),
        total_amount=Decimal("50.00"),
        created_at=datetime.now()
    )
    db.add(purchase)
    db.commit()
    
    # Réceptionner avec écart
    response = client.post(
        f"/api/internal/purchases/orders/{order.id}/receive",
        json={
            "user_id": 1,
            "lines": [
                {
                    "purchase_id": purchase.id,
                    "quantity_received": 18.0,  # Écart -2kg
                    "unit_price_invoiced": 2.80,  # Écart +0.30€
                    "condition": "DAMAGED",
                    "notes": "2kg abîmés"
                }
            ]
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["order"]["status"] == "RECEIVED"
    assert data["order"]["received_at"] is not None
    assert len(data["reception_details"]) == 1
    
    detail = data["reception_details"][0]
    assert detail["quantity_variance"] == -2.0
    assert detail["condition"] == "DAMAGED"


def test_reception_report(test_data, db: Session):
    """Test rapport d'écarts de réception."""
    
    order = SupplierOrder(
        store_id=1,
        supplier_id=1,
        status="RECEIVED",
        received_at=datetime.now(),
        created_at=datetime.now()
    )
    db.add(order)
    db.commit()
    
    # Ajouter ReceptionDetail avec écarts
    detail = ReceptionDetail(
        supplier_order_id=order.id,
        supplier_item_id=1,
        inventory_item_id=1,
        quantity_ordered=Decimal("20.0"),
        quantity_received=Decimal("18.0"),
        unit_price_ordered=Decimal("2.50"),
        unit_price_invoiced=Decimal("2.80"),
        condition="DAMAGED",
        notes="2kg abîmés",
        received_by_user_id=1,
        created_at=datetime.now()
    )
    detail.calculate_variances()
    db.add(detail)
    db.commit()
    
    response = client.get(f"/api/internal/purchases/orders/{order.id}/reception-report")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["has_variances"] is True
    assert data["total_quantity_variance"] == -2.0
    assert len(data["variances"]) == 1


def test_list_pending_orders(test_data, db: Session):
    """Test liste commandes en attente."""
    
    # Créer plusieurs commandes
    orders = [
        SupplierOrder(store_id=1, supplier_id=1, status="DRAFT", total_amount=Decimal("50"), created_at=datetime.now()),
        SupplierOrder(store_id=1, supplier_id=1, status="SENT", total_amount=Decimal("100"), created_at=datetime.now()),
        SupplierOrder(store_id=1, supplier_id=1, status="CONFIRMED", total_amount=Decimal("150"), created_at=datetime.now()),
        SupplierOrder(store_id=1, supplier_id=1, status="RECEIVED", total_amount=Decimal("200"), created_at=datetime.now()),
    ]
    db.add_all(orders)
    db.commit()
    
    response = client.get("/api/internal/purchases/orders/pending")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["total"] == 3  # DRAFT + SENT + CONFIRMED
    assert data["by_status"]["DRAFT"] == 1
    assert data["by_status"]["SENT"] == 1
    assert data["by_status"]["CONFIRMED"] == 1


def test_cancel_purchase_order(test_data, db: Session):
    """Test annulation commande."""
    
    order = SupplierOrder(
        store_id=1,
        supplier_id=1,
        status="SENT",
        total_amount=Decimal("100.00"),
        created_at=datetime.now()
    )
    db.add(order)
    db.commit()
    
    response = client.delete(f"/api/internal/purchases/orders/{order.id}")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["order"]["status"] == "CANCELLED"


def test_get_order_details(test_data, db: Session):
    """Test détails commande."""
    
    order = SupplierOrder(
        store_id=1,
        supplier_id=1,
        status="CONFIRMED",
        total_amount=Decimal("100.00"),
        created_at=datetime.now()
    )
    db.add(order)
    db.commit()
    
    response = client.get(f"/api/internal/purchases/orders/{order.id}")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["order"]["id"] == order.id
    assert data["order"]["status"] == "CONFIRMED"


# ============================================================
# Tests Suggestions Achats Auto
# ============================================================

def test_auto_purchase_suggestions(test_data):
    """Test suggestions achats automatiques."""
    
    response = client.get(
        "/api/internal/purchases/suggestions",
        params={
            "days_ahead": 7,
            "store_id": 1,
            "safety_margin": 1.2
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "summary" in data
    assert "suggestions" in data
    assert data["summary"]["total_suggestions"] >= 0
    
    # Vérifier structure suggestions
    if data["suggestions"]:
        suggestion = data["suggestions"][0]
        assert "ingredient_name" in suggestion
        assert "current_stock" in suggestion
        assert "needed_quantity" in suggestion
        assert "to_order" in suggestion
        assert "urgency" in suggestion
        assert suggestion["urgency"] in ["HIGH", "MEDIUM", "LOW"]


def test_suggestions_with_insufficient_stock(test_data):
    """Test suggestions quand stock insuffisant."""
    
    # Stock = 5kg tomate, besoin = 20 pizzas × 7 jours × 0.2kg = 28kg
    # Écart = 28kg - 5kg = 23kg à commander
    
    response = client.get(
        "/api/internal/purchases/suggestions",
        params={"days_ahead": 7, "store_id": 1}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Doit avoir suggestions pour Tomate et Mozzarella
    assert data["summary"]["total_suggestions"] >= 2
    
    # Vérifier urgence HIGH (stock < 50% besoin)
    high_urgency = [s for s in data["suggestions"] if s["urgency"] == "HIGH"]
    assert len(high_urgency) > 0


def test_suggestions_no_store_filter(test_data):
    """Test suggestions sans filtre magasin."""
    
    response = client.get(
        "/api/internal/purchases/suggestions",
        params={"days_ahead": 7}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Doit fonctionner sans store_id
    assert "suggestions" in data
    assert data["period"]["days_ahead"] == 7


# ============================================================
# Tests Modèles
# ============================================================

def test_reception_detail_variances(db: Session):
    """Test calcul variances ReceptionDetail."""
    
    detail = ReceptionDetail(
        supplier_order_id=1,
        supplier_item_id=1,
        inventory_item_id=1,
        quantity_ordered=Decimal("20.0"),
        quantity_received=Decimal("18.0"),
        unit_price_ordered=Decimal("2.50"),
        unit_price_invoiced=Decimal("2.80"),
        condition="OK",
        received_by_user_id=1,
        created_at=datetime.now()
    )
    
    detail.calculate_variances()
    
    assert detail.quantity_variance == Decimal("-2.0")
    assert detail.price_variance == Decimal("0.30")
    assert detail.has_quantity_variance() is True
    assert detail.has_price_variance() is True


def test_reception_detail_problematic(db: Session):
    """Test détection problème."""
    
    # OK sans écart
    detail1 = ReceptionDetail(
        quantity_ordered=Decimal("20.0"),
        quantity_received=Decimal("20.0"),
        condition="OK",
        created_at=datetime.now()
    )
    detail1.calculate_variances()
    assert detail1.is_problematic() is False
    
    # DAMAGED
    detail2 = ReceptionDetail(
        quantity_ordered=Decimal("20.0"),
        quantity_received=Decimal("18.0"),
        condition="DAMAGED",
        created_at=datetime.now()
    )
    detail2.calculate_variances()
    assert detail2.is_problematic() is True


def test_supplier_order_workflow(db: Session, test_store, test_supplier):
    """Test workflow complet SupplierOrder."""
    
    order = SupplierOrder(
        store_id=test_store.id,
        supplier_id=test_supplier.id,
        status="DRAFT",
        total_amount=Decimal("100.00"),
        created_at=datetime.now()
    )
    db.add(order)
    db.commit()
    
    # DRAFT → SENT
    order.mark_sent()
    assert order.status == "SENT"
    assert order.sent_at is not None
    
    # SENT → CONFIRMED
    order.mark_confirmed()
    assert order.status == "CONFIRMED"
    assert order.confirmed_at is not None
    
    # CONFIRMED → RECEIVED
    order.mark_received(user_id=1)
    assert order.status == "RECEIVED"
    assert order.received_at is not None
    assert order.received_by_user_id == 1


def test_supplier_order_cancel(db: Session, test_store, test_supplier):
    """Test annulation commande."""
    
    order = SupplierOrder(
        store_id=test_store.id,
        supplier_id=test_supplier.id,
        status="DRAFT",
        total_amount=Decimal("100.00"),
        created_at=datetime.now()
    )
    db.add(order)
    db.commit()
    
    order.cancel()
    assert order.status == "CANCELLED"


# ============================================================
# Tests Intégration
# ============================================================

def test_full_workflow_integration(test_data, db: Session):
    """Test intégration complète workflow."""
    
    # 1. Créer commande
    response1 = client.post(
        "/api/internal/purchases/orders",
        json={
            "store_id": 1,
            "supplier_id": 1,
            "lines": [{"supplier_item_id": 1, "quantity": 20.0}]
        }
    )
    assert response1.status_code == 200
    order_id = response1.json()["order_id"]
    
    # 2. Envoyer
    response2 = client.put(f"/api/internal/purchases/orders/{order_id}/send")
    assert response2.status_code == 200
    assert response2.json()["order"]["status"] == "SENT"
    
    # 3. Confirmer
    response3 = client.put(f"/api/internal/purchases/orders/{order_id}/confirm")
    assert response3.status_code == 200
    assert response3.json()["order"]["status"] == "CONFIRMED"
    
    # 4. Récupérer Purchase ID
    order = db.get(SupplierOrder, order_id)
    purchase_id = order.purchases[0].id
    
    # 5. Réceptionner
    response4 = client.post(
        f"/api/internal/purchases/orders/{order_id}/receive",
        json={
            "user_id": 1,
            "lines": [
                {
                    "purchase_id": purchase_id,
                    "quantity_received": 20.0,
                    "unit_price_invoiced": 2.50,
                    "condition": "OK"
                }
            ]
        }
    )
    assert response4.status_code == 200
    assert response4.json()["order"]["status"] == "RECEIVED"
    
    # 6. Vérifier rapport
    response5 = client.get(f"/api/internal/purchases/orders/{order_id}/reception-report")
    assert response5.status_code == 200
    assert response5.json()["has_variances"] is False  # Pas d'écart


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
