#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧾 API Interne : Orders (commandes internes)
------------------------------------------------------------
Fonctions couvertes :
 - Lister les commandes avec filtres (store, customer, status, dates)
 - Consulter le détail d’une commande
 - Créer une commande
 - Ajouter / modifier / supprimer des lignes (OrderItem)
 - Recalculer le total
 - Changer le statut (pending → completed / cancelled)
 - Supprimer une commande

URL base : /api/internal/orders
============================================================
"""

from __future__ import annotations
from datetime import datetime, date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc

from backend.db import get_db
from backend.models import MenuItem
from backend.models.orders import Orders
from backend.models.order_items import OrderItem

router = APIRouter(prefix="/api/internal/orders", tags=["orders"])

# ============================================================
# 📦 Schemas d'entrée (simples)
# ============================================================

class OrderItemIn(dict):
    """Payload attendu pour une ligne de commande."""
    # {"menu_item_id": 1, "quantity": 2, "unit_price": 12.9}
    pass


# ============================================================
# 🔎 LISTE & DÉTAIL
# ============================================================

@router.get("/", summary="Lister les commandes (avec filtres)")
def list_orders(
    db: Session = Depends(get_db),
    store_id: Optional[int] = Query(None, description="Filtrer par store_id"),
    customer_id: Optional[int] = Query(None, description="Filtrer par customer_id"),
    status: Optional[str] = Query(None, description="pending|completed|cancelled"),
    date_from: Optional[date] = Query(None, description="Date min (YYYY-MM-DD)"),
    date_to: Optional[date] = Query(None, description="Date max (YYYY-MM-DD)"),
    limit: int = Query(50, ge=1, le=200),
    page: int = Query(1, ge=1),
):
    q = db.query(Orders)

    if store_id is not None:
        q = q.filter(Orders.store_id == store_id)
    if customer_id is not None:
        q = q.filter(Orders.customer_id == customer_id)
    if status:
        q = q.filter(Orders.status == status)

    if date_from:
        q = q.filter(Orders.order_date >= datetime.combine(date_from, datetime.min.time()))
    if date_to:
        q = q.filter(Orders.order_date <= datetime.combine(date_to, datetime.max.time()))

    total = q.count()
    rows = (
        q.order_by(desc(Orders.order_date))
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "count": len(rows),
        "orders": [o.as_dict() for o in rows],
    }


@router.get("/{order_id}", summary="Détail d’une commande")
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Orders).filter(Orders.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable.")
    return order.as_dict()


# ============================================================
# ➕ CRÉATION & SUPPRESSION
# ============================================================

@router.post("/", summary="Créer une commande")
def create_order(
    db: Session = Depends(get_db),
    store_id: Optional[int] = Body(None),
    customer_id: Optional[int] = Body(None),
    items: Optional[List[OrderItemIn]] = Body(default=[]),
    source_system: Optional[str] = Body("internal"),
):
    """
    Crée une commande (vide ou avec items).
    `items` : liste d'objets {"menu_item_id": int, "quantity": int, "unit_price": float?}
    - Si unit_price non fourni, on prend MenuItem.selling_price.
    """
    order = Orders(
        store_id=store_id,
        customer_id=customer_id,
        status="pending",
        source_system=source_system,
    )
    db.add(order)
    db.flush()  # obtient l'ID

    total = 0.0
    for raw in (items or []):
        menu_item_id = int(raw.get("menu_item_id"))
        quantity = int(raw.get("quantity", 1))
        if quantity <= 0:
            raise HTTPException(status_code=400, detail="quantity doit être > 0")

        menu = db.query(MenuItem).filter(MenuItem.id == menu_item_id).first()
        if not menu:
            raise HTTPException(status_code=404, detail=f"MenuItem {menu_item_id} introuvable")

        unit_price = float(raw.get("unit_price")) if raw.get("unit_price") is not None else float(menu.selling_price or 0.0)
        item = OrderItem(order_id=order.id, menu_item_id=menu.id, quantity=quantity, unit_price=unit_price)
        item.compute_total()
        total += item.total_price
        db.add(item)

    order.total_amount = round(total, 2)
    db.commit()
    db.refresh(order)
    return {"status": "ok", "order": order.as_dict()}


@router.delete("/{order_id}", summary="Supprimer une commande")
def delete_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Orders).filter(Orders.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable.")
    db.delete(order)
    db.commit()
    return {"status": "ok", "deleted_id": order_id}


# ============================================================
# 🧾 GESTION DES LIGNES (OrderItem)
# ============================================================

@router.post("/{order_id}/items", summary="Ajouter des lignes à une commande")
def add_items(
    order_id: int,
    items: List[OrderItemIn] = Body(...),
    db: Session = Depends(get_db),
):
    order = db.query(Orders).filter(Orders.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable.")

    added = []
    for raw in items:
        menu_item_id = int(raw.get("menu_item_id"))
        quantity = int(raw.get("quantity", 1))
        if quantity <= 0:
            raise HTTPException(status_code=400, detail="quantity doit être > 0")

        menu = db.query(MenuItem).filter(MenuItem.id == menu_item_id).first()
        if not menu:
            raise HTTPException(status_code=404, detail=f"MenuItem {menu_item_id} introuvable")

        # unique pair (order_id, menu_item_id) — si déjà présent, on incrémente la quantité
        existing = (
            db.query(OrderItem)
            .filter(and_(OrderItem.order_id == order.id, OrderItem.menu_item_id == menu.id))
            .first()
        )
        unit_price = float(raw.get("unit_price")) if raw.get("unit_price") is not None else float(menu.selling_price or 0.0)

        if existing:
            existing.quantity += quantity
            existing.unit_price = unit_price  # on écrase au dernier prix fourni (choix métier)
            existing.compute_total()
            added.append(existing.as_dict())
        else:
            oi = OrderItem(order_id=order.id, menu_item_id=menu.id, quantity=quantity, unit_price=unit_price)
            oi.compute_total()
            db.add(oi)
            added.append(oi.as_dict())

    # Recalc total commande
    order.compute_total()
    db.commit()
    db.refresh(order)
    return {"status": "ok", "order": order.as_dict(), "items_added": added}


@router.put("/{order_id}/items/{item_id}", summary="Mettre à jour une ligne")
def update_item(
    order_id: int,
    item_id: int,
    quantity: Optional[int] = Body(None),
    unit_price: Optional[float] = Body(None),
    db: Session = Depends(get_db),
):
    order = db.query(Orders).filter(Orders.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable.")

    item = db.query(OrderItem).filter(and_(OrderItem.id == item_id, OrderItem.order_id == order_id)).first()
    if not item:
        raise HTTPException(status_code=404, detail="Ligne introuvable.")

    if quantity is not None:
        if quantity <= 0:
            raise HTTPException(status_code=400, detail="quantity doit être > 0")
        item.quantity = int(quantity)
    if unit_price is not None:
        item.unit_price = float(unit_price)

    item.compute_total()
    order.compute_total()
    db.commit()
    db.refresh(order)
    return {"status": "ok", "order": order.as_dict(), "item": item.as_dict()}


@router.delete("/{order_id}/items/{item_id}", summary="Supprimer une ligne")
def delete_item(order_id: int, item_id: int, db: Session = Depends(get_db)):
    order = db.query(Orders).filter(Orders.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable.")

    item = db.query(OrderItem).filter(and_(OrderItem.id == item_id, OrderItem.order_id == order_id)).first()
    if not item:
        raise HTTPException(status_code=404, detail="Ligne introuvable.")

    db.delete(item)
    db.flush()
    order.compute_total()
    db.commit()
    db.refresh(order)
    return {"status": "ok", "order": order.as_dict(), "deleted_item_id": item_id}


# ============================================================
# 🔄 STATUTS & RECALCUL
# ============================================================

@router.post("/{order_id}/recalculate", summary="Recalculer le total d’une commande")
def recalc_total(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Orders).filter(Orders.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable.")
    order.compute_total()
    db.commit()
    db.refresh(order)
    return {"status": "ok", "order": order.as_dict()}


@router.post("/{order_id}/status", summary="Changer le statut d’une commande")
def change_status(
    order_id: int,
    new_status: str = Body(..., embed=True, description="pending|completed|cancelled"),
    db: Session = Depends(get_db),
):
    if new_status not in ("pending", "completed", "cancelled"):
        raise HTTPException(status_code=400, detail="Statut invalide.")
    order = db.query(Orders).filter(Orders.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable.")

    order.status = new_status
    db.commit()
    db.refresh(order)
    return {"status": "ok", "order": order.as_dict()}
