#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧾 Mock Orders API – Délice’Go (v1.0)
------------------------------------------------------------
Endpoints factices pour simuler :
 • Les commandes clients (historique)
 • Les détails d'une commande
 • (utile pour test frontend avant vraie intégration ORM)
============================================================
"""

from __future__ import annotations
from fastapi import APIRouter, HTTPException
from datetime import date

router = APIRouter(prefix="/api/customers", tags=["mock_orders"])

# ============================================================
# 🧪 Données factices simulées
# ============================================================
MOCK_ORDERS = {
    1: [
        {
            "id": 1,
            "customer_id": 1,
            "date": str(date.today()),
            "total": 32.50,
            "items": [
                {"name": "Sushi Saumon", "qty": 2, "price": 12.75},
                {"name": "Poke Bowl Avocat", "qty": 1, "price": 7.00},
            ],
        },
        {
            "id": 2,
            "customer_id": 1,
            "date": "2025-10-15",
            "total": 24.80,
            "items": [
                {"name": "Pizza Burrata", "qty": 2, "price": 11.10},
                {"name": "Boisson Maison", "qty": 1, "price": 2.60},
            ],
        },
    ],
    2: [
        {
            "id": 3,
            "customer_id": 2,
            "date": "2025-10-18",
            "total": 14.50,
            "items": [
                {"name": "Sushi Mix", "qty": 1, "price": 10.90},
                {"name": "Dessert Matcha", "qty": 1, "price": 3.60},
            ],
        }
    ],
}

# ============================================================
# 📦 Endpoints publics simulés
# ============================================================

@router.get("/{customer_id}/orders")
def list_orders(customer_id: int):
    """
    Retourne toutes les commandes du client (mock).
    """
    orders = MOCK_ORDERS.get(customer_id)
    if not orders:
        raise HTTPException(status_code=404, detail="Aucune commande trouvée pour ce client.")
    return orders


@router.get("/{customer_id}/orders/{order_id}")
def get_order(customer_id: int, order_id: int):
    """
    Retourne le détail d'une commande spécifique (mock).
    """
    orders = MOCK_ORDERS.get(customer_id, [])
    for order in orders:
        if order["id"] == order_id:
            return order
    raise HTTPException(status_code=404, detail="Commande non trouvée.")


@router.post("/{customer_id}/orders")
def create_order(customer_id: int):
    """
    Simule la création d'une commande (mock frontend).
    """
    new_order = {
        "id": max(o["id"] for o in sum(MOCK_ORDERS.values(), [])) + 1,
        "customer_id": customer_id,
        "date": str(date.today()),
        "total": 0.0,
        "items": [],
    }
    MOCK_ORDERS.setdefault(customer_id, []).append(new_order)
    return {"message": "Commande créée (mock).", "order": new_order}
