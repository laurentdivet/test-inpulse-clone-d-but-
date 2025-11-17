#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧪 Test API : /api/internal/customer-orders (Délice’Go v13.3)
------------------------------------------------------------
Valide les endpoints internes du Dashboard Customer Orders :
  • /summary
  • /by-store
  • /by-item

Préconditions :
 - Backend FastAPI opérationnel (localhost:8000)
 - Base de données peuplée via seed_database_v3.py
 - Tables : customer_orders, customer_order_items, stores, menu_items
============================================================
"""

from __future__ import annotations
import pytest
from decimal import Decimal
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


@pytest.fixture(scope="module")
def auth_headers():
    """Crée un utilisateur de test et retourne les headers d'authentification."""
    # Créer un utilisateur
    user_data = {"email": "test_co@delicego.fr", "password": "TestPass123!"}
    reg_res = client.post("/api/auth/register", json=user_data)
    print(f"🔹 Registration status: {reg_res.status_code}, response: {reg_res.text[:200]}")
    
    # Se connecter
    res = client.post("/api/auth/login", json=user_data)
    print(f"🔹 Login status: {res.status_code}, response: {res.text[:200]}")
    
    if res.status_code != 200:
        raise Exception(f"Login failed: {res.status_code} - {res.text}")
    
    token = res.json()["access_token"]
    
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.order(1)
def test_customer_orders_summary(auth_headers):
    """Teste le endpoint /summary : retour JSON cohérent et sans erreur 500."""
    response = client.get("/api/internal/customer-orders/summary", headers=auth_headers)

    assert response.status_code == 200, f"❌ Statut HTTP inattendu: {response.status_code}"
    data = response.json()

    # Vérifications de base
    assert isinstance(data, dict), "❌ La réponse n'est pas un objet JSON."
    for key in ["total_orders", "total_customers", "total_revenue", "avg_order_value"]:
        assert key in data, f"❌ Clé manquante dans summary: {key}"
        assert isinstance(data[key], (int, float, Decimal)), f"❌ Valeur invalide pour {key}"

    print(f"✅ Résumé commandes OK : {data}")


@pytest.mark.order(2)
def test_customer_orders_by_store(auth_headers):
    """Teste le endpoint /by-store : chaque ligne contient store_name et total_revenue."""
    response = client.get("/api/internal/customer-orders/by-store", headers=auth_headers)

    assert response.status_code == 200, f"❌ Statut HTTP inattendu: {response.status_code}"
    data = response.json()

    assert isinstance(data, list), "❌ La réponse /by-store doit être une liste."
    if data:
        first = data[0]
        assert "store_name" in first and "total_revenue" in first, "❌ Champs manquants dans /by-store."
        assert isinstance(first["total_revenue"], (float, int)), "❌ total_revenue invalide."
    else:
        print("⚠️ Aucun store trouvé — base probablement vide (OK si seed partiel).")

    print(f"✅ Données /by-store OK ({len(data)} lignes).")


@pytest.mark.order(3)
def test_customer_orders_by_item(auth_headers):
    """Teste le endpoint /by-item : retour cohérent et valeurs numériques."""
    response = client.get("/api/internal/customer-orders/by-item", headers=auth_headers)

    assert response.status_code == 200, f"❌ Statut HTTP inattendu: {response.status_code}"
    data = response.json()

    assert isinstance(data, list), "❌ La réponse /by-item doit être une liste."
    if data:
        first = data[0]
        for key in ["item_name", "total_quantity", "total_revenue"]:
            assert key in first, f"❌ Clé manquante dans /by-item: {key}"
        assert isinstance(first["total_quantity"], (int, float)), "❌ total_quantity invalide."
        assert isinstance(first["total_revenue"], (int, float)), "❌ total_revenue invalide."
    else:
        print("⚠️ Aucun produit trouvé — base probablement vide (OK si seed partiel).")

    print(f"✅ Données /by-item OK ({len(data)} lignes).")
