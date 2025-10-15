#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🛒 API Publique : Commandes clients (Frontend Délice’Go)
------------------------------------------------------------
Permet aux clients de :
 - Créer une commande à partir de leur panier
 - Consulter l’historique de leurs commandes
 - Voir le détail d’une commande existante

🎯 Endpoints :
   POST /api/public/orders/                → Crée une nouvelle commande
   GET  /api/public/orders/{customer_id}   → Liste les commandes d’un client
   GET  /api/public/orders/detail/{order_id} → Détail d’une commande
============================================================
"""

from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Body, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional

from backend.db import get_db
from backend.models import (
    CustomerOrder,
    CustomerOrderItem,
    MenuItem,
)

router = APIRouter(prefix="/api/public/orders", tags=["orders"])

# ============================================================
# 📦 ROUTE : Création d’une commande
# ============================================================

@router.post("/", summary="Créer une nouvelle commande client")
def create_order(
    customer_id: int = Query(..., description="Identifiant du client"),
    delivery_slot_id: Optional[int] = Query(None, description="Créneau de livraison sélectionné"),
    items: List[dict] = Body(..., description="Liste des produits du panier : [{'menu_item_id': int, 'quantity': int}]"),
    db: Session = Depends(get_db),
):
    """
    🛍️ Crée une commande client à partir d'une liste d'articles.

    Exemple `items` :
    ```json
    [
      {"menu_item_id": 1, "quantity": 2},
      {"menu_item_id": 5, "quantity": 1}
    ]
    ```
    """
    if not items:
        raise HTTPException(status_code=400, detail="Aucun article fourni dans la commande.")

    order_total = 0.0
    order_items: list[CustomerOrderItem] = []

    # Vérification et calcul du total
    for it in items:
        menu_item = db.query(MenuItem).filter(MenuItem.id == it["menu_item_id"], MenuItem.is_active == True).first()
        if not menu_item:
            raise HTTPException(status_code=404, detail=f"Produit {it['menu_item_id']} introuvable ou inactif.")

        qty = max(1, int(it.get("quantity", 1)))
        subtotal = float(menu_item.selling_price or 0.0) * qty
        order_total += subtotal

        order_items.append(
            CustomerOrderItem(
                menu_item_id=menu_item.id,
                quantity=qty,
                unit_price=menu_item.selling_price,
                total_price=subtotal,
            )
        )

    # Création de la commande principale
    order = CustomerOrder(
        customer_id=customer_id,
        delivery_slot_id=delivery_slot_id,
        total_amount=round(order_total, 2),
        status="pending",
    )

    db.add(order)
    db.flush()  # obtient l'ID avant insertion des items

    for item in order_items:
        item.order_id = order.id
        db.add(item)

    db.commit()
    db.refresh(order)

    return {
        "status": "ok",
        "message": "Commande créée avec succès",
        "order_id": order.id,
        "total": round(order_total, 2),
        "items": [i.as_dict() for i in order_items],
    }


# ============================================================
# 📜 ROUTE : Historique commandes client
# ============================================================

@router.get("/{customer_id}", summary="Liste des commandes d’un client")
def list_orders_by_customer(
    customer_id: int,
    db: Session = Depends(get_db),
):
    """
    🔎 Retourne la liste des commandes passées par un client donné.
    """
    orders = (
        db.query(CustomerOrder)
        .filter(CustomerOrder.customer_id == customer_id)
        .order_by(desc(CustomerOrder.created_at))
        .all()
    )

    if not orders:
        return {"customer_id": customer_id, "count": 0, "orders": []}

    return {
        "customer_id": customer_id,
        "count": len(orders),
        "orders": [o.as_dict() for o in orders],
    }


# ============================================================
# 📦 ROUTE : Détail d’une commande spécifique
# ============================================================

@router.get("/detail/{order_id}", summary="Détail complet d’une commande")
def get_order_detail(order_id: int, db: Session = Depends(get_db)):
    """
    Retourne les détails complets d’une commande (produits, quantités, montants).
    """
    order = (
        db.query(CustomerOrder)
        .filter(CustomerOrder.id == order_id)
        .first()
    )

    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable.")

    return order.as_dict()
