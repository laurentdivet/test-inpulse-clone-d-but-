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
import requests
import pytest
from decimal import Decimal

BASE_URL = "http://127.0.0.1:8000/api/internal/customer-orders"


@pytest.mark.order(1)
def test_customer_orders_summary():
    """Teste le endpoint /summary : retour JSON cohérent et sans erreur 500."""
    url = f"{BASE_URL}/summary"
    try:
        response = requests.get(url, timeout=5)
    except requests.exceptions.RequestException as e:
        pytest.fail(f"❌ Erreur connexion API: {e}")

    assert response.status_code == 200, f"❌ Statut HTTP inattendu: {response.status_code}"
    data = response.json()

    # Vérifications de base
    assert isinstance(data, dict), "❌ La réponse n'est pas un objet JSON."
    for key in ["total_orders", "total_customers", "total_revenue", "avg_basket"]:
        assert key in data, f"❌ Clé manquante dans summary: {key}"
        assert isinstance(data[key], (int, float, Decimal)), f"❌ Valeur invalide pour {key}"

    print(f"✅ Résumé commandes OK : {data}")


@pytest.mark.order(2)
def test_customer_orders_by_store():
    """Teste le endpoint /by-store : chaque ligne contient store_name et total_revenue."""
    url = f"{BASE_URL}/by-store"
    try:
        response = requests.get(url, timeout=5)
    except requests.exceptions.RequestException as e:
        pytest.fail(f"❌ Erreur connexion API: {e}")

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
def test_customer_orders_by_item():
    """Teste le endpoint /by-item : retour cohérent et valeurs numériques."""
    url = f"{BASE_URL}/by-item"
    try:
        response = requests.get(url, timeout=5)
    except requests.exceptions.RequestException as e:
        pytest.fail(f"❌ Erreur connexion API: {e}")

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
